"""Joint raw support and traffic on a finite library of transported pairs."""

from functools import reduce
from operator import or_

from ..twentyeight import transport as t
from ..twentyeight.common import XXVI
from .common import old as previous


def optimize(r, prior, rows):
    n = len(rows)
    full = (1 << n) - 1
    raw = reduce(or_, (a | b for h, a, b in r["pairs"]))
    prev = reduce(or_, (a | b for labels, fee, a, b in prior["classes"]))
    vec = {}

    def accepted(a):
        if a not in vec:
            vec[a] = sum(
                1 << i
                for i, (_, (v, d, _)) in enumerate(rows)
                if (a & v).bit_count() % 2 == 0
                and all(
                    (a & u).bit_count() % 2 or (a & w).bit_count() % 2 for u, w in d
                )
            )
        return vec[a]

    pool = {}

    def add(a, b):
        h = accepted(a) & accepted(b) & accepted(a ^ b)
        if h:
            a, b = sorted((a, b, a ^ b), key=lambda x: (x.bit_count(), x))[:2]
            before = pool.get((h, a | b))
            if (
                before is None
                or sum(x.bit_count() for x in before) > a.bit_count() + b.bit_count()
            ):
                pool[h, a | b] = (a, b)
        return h

    for _, a, b in r["pairs"]:
        add(a, b)
    for _, _, a, b in prior["classes"]:
        add(a, b)
    # Every signature column is represented by one raw bit. For extra
    # bits keep distinct signatures, including those on prior supports.
    vs = {v for _, (v, _, _) in rows} | {
        u for _, (_, ds, _) in rows for p in ds for u in p
    }
    extra = {}
    for i in range(max(v.bit_length() for v in vs)):
        x = 1 << i
        if not raw & x:
            extra.setdefault(tuple(bool(v & x) for v in sorted(vs)), x)
    base = [0]
    for i in range(raw.bit_length()):
        if raw >> i & 1:
            base += [x | 1 << i for x in base]
    for q in [0, *extra.values()]:
        # A plane using q has one form avoiding q and two containing q.
        for a in base[1:]:
            if accepted(a):
                for b in base:
                    if b < (a ^ b) and accepted(b | q):
                        add(a, b | q)
    orig = len(pool)
    # Price the installation of a support and one class transmission.
    # An address class pays one packet per request plus the parity work
    # of each form, weighted by its context frequency.
    freq = [1 + j % 3 for j in range(n)]

    def bill(a, b):
        return 1 + a.bit_count() + b.bit_count()

    def cost(pairs):
        return sum(
            f
            * min(
                bill(a, b)
                for a, b in pairs
                if accepted(a) & accepted(b) & accepted(a ^ b) & (1 << i)
            )
            for i, f in enumerate(freq)
        )

    before = [prev.bit_count(), cost([(a, b) for _, _, a, b in prior["classes"]])]
    after = [raw.bit_count(), cost([(a, b) for _, a, b in r["pairs"]])]
    # Consider the old support, its union with the new one and all trial
    # one-bit enlargements. Within each, permit every compatible pair.
    cand = []
    for s in sorted({raw, prev, raw | prev} | {raw | v for v in extra.values()}):
        acts = []
        for i, (_, (_, _, verify)) in enumerate(rows):
            opt = min(
                (
                    (bill(a, b), a, b)
                    for (h, m), (a, b) in pool.items()
                    if h >> i & 1 and not m & ~s
                ),
                default=None,
            )
            if not opt:
                break
            acts.append(opt)
        if len(acts) == len(rows):
            paid = reduce(or_, (a | b for _, a, b in acts))
            cand.append(
                (
                    paid.bit_count(),
                    sum(f * u[0] for f, u in zip(freq, acts, strict=True)),
                    acts,
                )
            )
    front = []
    for k in sorted({g for g, v, w in cand}):
        z = min((v, g, w) for g, v, w in cand if g <= k)
        if not front or z[0] < front[-1][0]:
            front.append(z)
            for (_, (_, _, verify)), (_, a, b) in zip(rows, z[2], strict=True):
                verify([a, b])
    # For prefix bits alone, send the shortest compatible codeword.
    # An earlier class can absorb all remaining eligible addresses.
    # Solve by recursive residual covers, preserving the histogram of
    # class masses. Huffman pricing at the root then gives the optimum.
    from functools import cache
    from heapq import heapify, heappop, heappush

    def huffman(v):
        heap = list(v)
        heapify(heap)
        total = 0
        while len(heap) > 1:
            k = heappop(heap) + heappop(heap)
            total += k
            heappush(heap, k)
        return total

    @cache
    def mass(h):
        return sum(f for i, f in enumerate(freq) if h >> i & 1)

    @cache
    def covers(sets):
        target = reduce(or_, sets, 0)
        if not target:
            return {(): ()}
        if target in sets:
            return {(mass(target),): (target,)}
        out = {}
        for h in sets:
            rest = tuple(sorted({q & ~h for q in sets if q & ~h}))
            rest = tuple(
                q for q in rest if not any(z != q and q & ~z == 0 for z in rest)
            )
            for v, seq in covers(rest).items():
                key = tuple(sorted((mass(h), *v), reverse=True))
                out.setdefault(key, (h, *seq))
        return out

    def traffic(menu):
        by = {}
        for a, b in menu:
            v = accepted(a) & accepted(b) & accepted(a ^ b)
            if v:
                by.setdefault(v, (a, b))
        sets = tuple(
            sorted(h for h in by if not any(h != z and not h & ~z for z in by))
        )
        assert reduce(or_, sets) == full
        best = min((huffman(v), v, seq) for v, seq in covers(sets).items())
        chosen = []
        for h in best[2]:
            a, b = next(v for z, v in by.items() if z & h == h)
            chosen.append((h, a, b))
        return best[0], best[1], chosen

    before.append(traffic([(a, b) for _, _, a, b in prior["classes"]]))
    after.append(traffic([(a, b) for _, a, b in r["pairs"]]))
    options = {}
    for s in sorted({raw, prev, raw | prev} | {raw | v for v in extra.values()}):
        menu = [pair for (_, m), pair in pool.items() if not m & ~s]
        code = traffic(menu)
        size = reduce(or_, (a | b for h, a, b in code[2])).bit_count()
        options[size] = min(options.get(size, code), code)
    codes = []
    for size, code in sorted(options.items()):
        if codes and codes[-1][1] <= code[0]:
            continue
        for h, a, b in code[2]:
            for i, (_, (_, _, verify)) in enumerate(rows):
                if h >> i & 1:
                    verify([a, b])
        codes.append([size, *code])
    return dict(prior=before, current=after, options=orig, front=front, codes=codes)


def run(times, inputs):
    from collections import defaultdict

    from ..twentyeight.common import get

    panel = get("transport", t.XXV)

    old = get("transport", XXVI)
    failed = {tuple(key) for key, n, v in old["joint"] if v.get("impossible")}
    cases = {}
    together = defaultdict(list)
    index = iter(old["individual"])
    for k, kind, m, c, ok, row in panel["records"]:
        if k not in cases:
            cases[k] = t.instance(k)
        n, _, drop = t.quotient(cases[k], m)(c)
        for d in (6, 13, 14):
            item = drop(d)
            tag, typ, z, u, b, res = next(index)
            assert [tag, typ, z, u, b] == [k, kind, m, c, d]
            item[-1](res["pair"])
            together[k, m, d, n].append((c, item))
    assert not list(index)
    prior = {tuple(k): v for k, v in get("transport")["results"]}
    latest = {tuple(k): v for k, v in previous("transport")["results"]}
    return [
        [key, optimize(latest[key], prior[key], together[key])]
        for key in sorted(failed)
    ]
