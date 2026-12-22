"""Joint raw support and traffic on a finite library of transported pairs."""

from functools import reduce
from operator import or_

from ..thirty.common import earlier as previous
from ..twentyeight import transport as t
from ..twentyeight.common import XXVI


def optimize(r, prior, rows, exe, prior_front, order=4):
    n = len(rows)
    full = (1 << n) - 1
    raw = reduce(or_, (a | b for h, a, b in r["pairs"]))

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
    from itertools import combinations

    for x, y in combinations(extra.values(), 2):
        for a in base:
            if accepted(a | x):
                for b in base:
                    if accepted(b | y):
                        add(a | x, b | y)
            if a and accepted(a):
                for b in base:
                    if b < (a ^ b) and accepted(b | x | y):
                        add(a, b | x | y)
    types = [0, 0, 0]
    for x, y, z in combinations(extra.values(), 3):
        for kind, pairs in enumerate(
            [[(0, x | y | z)], [(x, y | z), (y, x | z), (z, x | y)], [(x | z, y | z)]]
        ):
            for u, v in pairs:
                A = [(a | u, accepted(a | u)) for a in base if accepted(a | u)]
                B = [(a | v, accepted(a | v)) for a in base if accepted(a | v)]
                for a, c in A:
                    for b, d in B:
                        if c & d and (u or b < (a ^ b)) and add(a, b):
                            types[kind] += 1
    before = set(h for h, m in pool)
    types = [0, 0, 0]
    from itertools import product
    from functools import cache

    @cache
    def eligible(u):
        return [(a | u, accepted(a | u)) for a in base if accepted(a | u)]

    # Nonzero restriction columns modulo GL(2,2) are unlabelled partitions.
    patterns = [
        p
        for p in product(range(1, 4), repeat=order)
        if all(t <= max(p[:j], default=0) + 1 for j, t in enumerate(p))
    ]
    assert len(patterns) == (14 if order == 4 else 41)
    for bits4 in (
        q for h in range(4, order + 1) for q in combinations(extra.values(), h)
    ):
        for p in patterns if len(bits4) == order else sorted({q[:4] for q in patterns}):
            u, v = (sum(x for x, t in zip(bits4, p) if t & i) for i in [2, 1])
            for a, c in eligible(u):
                if not a:
                    continue
                for b, d in eligible(v):
                    if c & d and (u or b < (a ^ b)) and add(a, b):
                        types[max(p) - 1] += 1
    orig = len(pool)
    # Price the installed raw support and frequency-weighted prefix bits.
    freq = [1 + j % 3 for j in range(n)]

    # For prefix bits alone, send the shortest compatible codeword.
    # An earlier class can absorb all remaining eligible addresses.
    # Solve by recursive residual covers, preserving the histogram of
    # class masses. Huffman pricing at the root then gives the optimum.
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

    answers = {}
    visits = 0

    # Incumbents remain available when the four-column library is added.
    # An improving prefix tree of cost < 2 * total mass must have a
    # one-bit leaf. Assign that leaf every eligible address, then recurse.
    # Only use the full histogram enumeration if this argument runs out.
    def improve(sets, ceiling):
        h = reduce(or_, sets)
        if h in sets:
            return (0, (h,)) if ceiling > 0 else None
        total = mass(h)
        if ceiling <= total:
            return None
        if ceiling > 2 * total:
            price, seq = min((huffman(v), seq) for v, seq in covers(sets).items())
            return (price, seq) if price < ceiling else None
        result = None
        for g in sorted(sets, key=mass, reverse=True):
            left = total - mass(g)
            if total + left >= ceiling and not any(g | a == h for a in sets):
                continue
            rest = tuple(sorted({q & ~g for q in sets if q & ~g}))
            val = improve(rest, ceiling - total)
            if val:
                ceiling = total + val[0]
                result = ceiling, (g, *val[1])
                if ceiling == total:
                    break
        return result

    for k, target, _, code in prior_front:
        seed = reduce(or_, (a | b for h, a, b in code))
        assert seed.bit_count() == k
        assert all(
            (h, a | b) in pool or any(h & ~v == 0 and m & ~seed == 0 for v, m in pool)
            for h, a, b in code
        )
        answers[k] = (target, seed)
    by = {}
    for h, m in pool:
        if h not in by or m.bit_count() < by[h].bit_count():
            by[h] = m
    sets = tuple(sorted(h for h in by if not any(h != z and not h & ~z for z in by)))
    win = improve(sets, target)
    if win:
        target, seq = win
        seed = reduce(
            or_,
            (
                min((m for z, m in by.items() if not h & ~z), key=int.bit_count)
                for h in seq
            ),
        )
        answers[seed.bit_count()] = (target, seed)
    stop = min(k for k, (v, s) in answers.items() if v == target)

    def report(s, family):
        if reduce(or_, family, 0) != full:
            return
        k = s.bit_count()
        if any(c[0] == target and j <= k for j, c in answers.items()):
            return
        limit = min(
            (v for j, (v, _) in answers.items() if j <= k), default=n * mass(full)
        )
        win = improve(family, limit)
        if win:
            answers[k] = (win[0], s)
        if covers.cache_info().currsize > 50000:
            covers.cache_clear()

    from subprocess import check_output

    raw = reduce(or_, [m for h, m in pool])
    bits = [1 << i for i in range(raw.bit_length()) if raw >> i & 1]
    ids = sorted({h for h, m in pool})
    index = {h: i for i, h in enumerate(ids)}
    txt = [f"{len(bits)} {len(ids)} {len(pool)} {full} {stop}", " ".join(map(str, ids))]
    for h, m in pool:
        a = sum(1 << i for i, b in enumerate(bits) if m & b)
        txt.append(f"{a} {index[h]}")
    for line in check_output([exe], input="\n".join(txt), text=True).splitlines():
        a, *family = map(int, line.split())
        report(sum(b for i, b in enumerate(bits) if a >> i & 1), tuple(family))
        visits += 1
    codes = []
    for k, (v, s) in sorted(answers.items()):
        if codes and codes[-1][1] <= v:
            continue
        code = traffic([pair for (_, m), pair in pool.items() if not m & ~s])
        assert code[0] == v
        for h, a, b in code[2]:
            for i, (_, (_, _, verify)) in enumerate(rows):
                if h >> i & 1:
                    verify([a, b])
        codes.append([k, *code])
    assert codes[-1][1] == target
    return dict(
        front=codes,
        states=visits,
        options=orig,
        types=types,
        classes=[len(before), len(ids)],
        supports=2 ** len(bits),
        pricedBelow=stop,
    )


def run(times, inputs, order=4):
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
    if callable(order):
        return order(together)
    prior = {tuple(k): v for k, v in get("transport")["results"]}
    latest = {tuple(k): v for k, v in previous("transport")["results"]}
    from pathlib import Path
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as d:
        exe = Path(d) / "lib"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                Path(__file__).with_name("library.cpp"),
                "-o",
                exe,
            ]
        )
        from .common import get as control

        fronts = {tuple(k): v["front"] for k, v in control("transport")}
        if order == 5:
            from ..thirtyfour.common import get as nextdata

            fronts.update({tuple(k): v["front"] for k, v in nextdata("transport")})
        return [
            [
                key,
                optimize(
                    latest[key], prior[key], together[key], exe, fronts[key], order
                ),
            ]
            for key in sorted(failed)
            if key[1] == 170880 and (order == 4 or key[2] == 13)
        ]
