"""Labelled pivot measurements across two marked losses."""

from collections import Counter, defaultdict
from functools import cache
from itertools import chain, combinations
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from zlib import compress, decompress

from ..nine.matrix import build
from ..twentyfive import incidence
from ..twentysix import digits as old
from ..twentysix import harmonics
from .common import HERE, get

u = old.u


def frame(t, names, k):
    loops, h = old.chart(t, names, [] if k < 0 else [k])
    before = t[4]
    loc = {(z, a): j for j, (_, a, z, b, _) in enumerate(before)}
    fields = [(loc[z, a], loc.get((z, b), 63)) for _, a, z, b, _ in loops]
    q = t[7]
    r = 0
    if len(loops) == len(before) - 2:
        mid = old.route.rebase(old.old.N, names, [*t[2], k])
        r = old.old.projection(before, mid)[0]
    return loops, h, fields, [q, r] if r else [q]


def prepare():
    keys, bases = old.words()
    names = old.names_()
    words = sorted(
        {
            tuple(row[i] for i in range(6) if m >> i & 1)
            for row in keys
            for m in range(64)
        }
    )
    indices = {v: i for i, v in enumerate(words)}
    ids = [
        [indices[tuple(row[j] for j in range(6) if m >> j & 1)] for m in range(64)]
        for row in keys
    ]
    axes = sorted(set(chain.from_iterable(keys)))
    address = [-1, *get("digits")["rows"][0]["second"]]
    return bases, names, words, ids, axes, address


def protocol(t, data):
    bases, names, words, ids, axes, addresses = data
    before = t[4]
    out = [
        f"{len(addresses)} {len(axes)} {len(words)}",
        old.textrows([r for b in u.BASES for r in u.observe(before, b)]),
    ]
    out.extend(old.textrows(u.observe(before, bases[i])) for i in axes)
    out.extend(" ".join(map(str, [len(w), *(axes.index(i) for i in w)])) for w in words)
    actual = []
    for j in addresses:
        a = 84 - j if t[0] == 60 and j in (14, 70) else j
        actual.append(a)
        loops, h, fields, ker = frame(t, names, a)
        out.append(
            " ".join(
                map(
                    str,
                    [
                        len(loops),
                        h,
                        ker[0],
                        ker[-1] if len(ker) > 1 else 0,
                        *chain.from_iterable(fields),
                    ],
                )
            )
        )
    return "\n".join(out) + "\n", actual


def decode(raw, data):
    n = len(data[2])
    stack = []
    for line in raw.splitlines():
        a, b, g, *p = map(int, line.split())
        stack.append((a, b, g, tuple(p)))
    assert len(stack) == n * len(data[-1])
    return [stack[i : i + n] for i in range(0, len(stack), n)]


def expand(table, indices):
    arr = [table[j] for j in indices]
    gaps = u.zeta(u.coefficients([v[2] for v in arr]))
    return [(v[0], v[1], g, v[3]) for v, g in zip(arr, gaps)]


def literal(t, data, k, idx):
    bases, names, words, *_ = data
    before = t[4]
    loops, h, fields, ker = frame(t, names, k)
    carry = old.projected(before, loops)

    def binary(x):
        return u.parity(carry(incidence.unpack(x, len(before))))

    axes = [bases[j] for j in words[idx]]
    raw = [{b: u.observe(w, b) for b in (*u.BASES, *axes)} for w in (before, loops)]
    states = [
        u.reduce_flags([r for b in (*u.BASES, *axes) for r in obs[b]]) for obs in raw
    ]
    want = u.flags(states[1])

    def rank(g):
        return next(
            (i + 1 for i, w in enumerate(g) if len(u.basis(w + [h])) == len(w)), 4
        )

    masks, _, pred = incidence.repair(*states, ker, binary, carry)
    sep = (
        want[-1]
        if not axes
        else u.basis(
            [
                v
                for j in axes
                for v in u.flags(
                    u.reduce_flags([r for b in (*u.BASES, j) for r in raw[1][b]])
                )[-1]
            ]
        )
    )
    gap = (1 << (len(loops) - len(sep))) - (1 << (len(loops) - len(want[-1])))
    best = tuple(m for m in masks if m.bit_count() == masks[0].bit_count())
    return rank(want), rank(pred), gap, best


def verify(t, data, panels, actual):
    bases, names, words, ids, axes, addresses = data
    oldidx = 0 if t[0] == 10 else 1
    x = get("digits")["rows"][oldidx]
    baseline = get("harmonics")["digits"]
    if oldidx:
        baseline = baseline["other"]
    raw = decompress(bytes.fromhex(x["codes"]))
    assert len(x["maxima"]) == 87 and max(x["effective"]) == 17
    for i, arr in enumerate(ids):
        mask = expand(panels[0], arr)
        if [[a, b, c, list(m)] for a, b, c, m in mask] != baseline["records"][i]:
            raise ArithmeticError("old pivots")
        for r, j in enumerate(actual[1:], 1):
            pos = (170 * x["second"].index(j) + i) * 7
            a = [
                panels[r][arr[63]][0],
                *[panels[r][arr[63 ^ (1 << k)]][0] for k in range(5, -1, -1)],
            ]
            if list(raw[pos : pos + 7]) != a:
                raise ArithmeticError("old arrivals")
    checks = 0
    for j, k in enumerate(actual):
        first = next((i for i, row in enumerate(panels[j]) if len(row[3]) > 1), None)
        for i in [ids[0][63], ids[(j * 19) % 170][(j * 5 + 21) % 64], first]:
            if i is None:
                continue
            if literal(t, data, k, i) != panels[j][i]:
                raise ArithmeticError((k, i, "literal"))
            checks += 1
    return checks


def signals(rec, alias):
    data = [rec[harmonics.aliases(i) if alias else i] for i in range(64)]
    signs = [(r[2] > 0) - (r[2] < 0) for r in data]
    vals = signs
    for j in (1, 2, 4, 8, 16, 32):
        vals = [x + vals[i | j] for i, x in enumerate(vals)]
    return [
        ((x, vals[i], *(vals[i | j] for j in (1, 2, 4, 8, 16, 32))), data[i][3])
        for i, x in enumerate(signs)
    ]


def bits(m):
    while m:
        v = m & -m
        yield v
        m -= v


def antichain(xs):
    ans = []
    for x in sorted(set(xs), key=lambda j: (j.bit_count(), j)):
        if not any(a & x == a for a in ans):
            ans.append(x)
    return tuple(ans)


@cache
def hit(edges):
    # Choose the least selected bit of the first edge, excluding earlier
    # bits in later branches so no optimal mask is counted twice.
    if not edges:
        return (0, 1, 0, 0, 0)
    if not edges[0]:
        return (99, 0, 0, 0, 0)
    best = 99
    total = 0
    must = can = show = forbidden = 0
    for b in bits(edges[0]):
        left = antichain(k & ~forbidden for k in edges if not k & b)
        d, n, a, c, t = hit(left)
        if d + 1 < best:
            best, total, must, can, show = d + 1, n, a | b, c | b, t | b
        elif best == d + 1:
            total += n
            must &= a | b
            can |= c | b
            show = min(show, t | b)
        forbidden |= b
    return (best, total, must, can, show)


def conflicts(g):
    # Directly enumerate minimal obstructions. Once the common actions
    # are known, only later menus that strictly shrink them can matter.
    xs = sorted(g)
    first, common = set(), set()
    hidden = 0
    larger = 0
    for a, b in combinations(xs, 2):
        delta = a[0] ^ b[0]
        if delta:
            first.add(delta)
            if set(a).isdisjoint(b):
                common.add(delta)
        else:
            hidden += 1

    def visit(t, left, base, seen, edge):
        nonlocal larger
        for i in range(t, len(xs)):
            r = xs[i]
            overlap = left.intersection(r)
            if len(overlap) == len(left) or any(set(a).isdisjoint(r) for a in seen):
                continue
            bits = edge | (base ^ r[0])
            if not overlap:
                common.add(bits)
                larger += 1
            else:
                visit(i + 1, overlap, base, seen + [r], bits)

    if len(xs) > 2 and sum(len(m) > 1 for m in xs) >= 3:
        for i, x in enumerate(xs):
            if len(x) > 1:
                visit(i + 1, set(x), x[0], [x], 0)
    return first, common, hidden, larger


def split(sigs, versions):
    buckets = defaultdict(set)
    for k in versions:
        for j, (f, t) in enumerate(sigs[k]):
            buckets[f].add(t)
    first = set()
    common = set()
    impossible = multi = 0
    for g in buckets.values():
        if len(g) < 2:
            continue
        a, b, c, d = conflicts(g)
        first.update(a)
        common.update(b)
        impossible += bool(c)
        multi += d
    return antichain(first), antichain(common), impossible, multi


def catalog(data, panels):
    # Input signatures in order nominal history 10, alias 10,
    # nominal history 60 and alias 60.
    tags = [(0,), (2,), (0, 2), (1, 3), (0, 1, 2, 3)]
    global_edges = [[set(), set()] for tag in tags]
    lists = [[] for tag in tags]
    certifications = {}
    masks = {}
    answers = []
    delta = Counter()
    for x, (left, r) in enumerate(zip(*panels)):
        for y, ids in enumerate(data[3]):
            a, b = expand(left, ids), expand(r, ids)
            for w, z in zip(a, b):
                diff = tuple(v != u for v, u in zip(w, z))
                if any(diff):
                    delta[x > 0, diff] += 1
            f = [signals(t, u) for t in (a, b) for u in (False, True)]
            for j, tag in enumerate(tags):
                first, shared, n, m = split(f, tag)
                k = []
                for bidx, edges in enumerate((first, shared)):
                    if x:
                        global_edges[j][bidx].update(edges)
                    marker = masks.setdefault(edges, len(masks))
                    if marker == len(answers):
                        answers.append([edges, hit(edges)])
                    k.append(marker)
                lists[j].append([*k, n, m])
                criteria = [bool(first), first != shared, n > 0, m > 0]
                if not x:
                    continue
                for h, ok in enumerate(criteria):
                    if ok and (j, h) not in certifications:
                        certifications[j, h] = [
                            j,
                            h,
                            x,
                            y,
                            first,
                            shared,
                            [[[list(s), m] for s, m in f[k]] for k in tag],
                        ]
    global_min = []
    for i, edge in enumerate(global_edges):
        row = []
        for subset in edge:
            basis = antichain(subset)
            winner = hit(basis)
            assert all(x & winner[-1] for x in subset)
            row.append([len(subset), basis, winner])
        global_min.append(row)
    streams = []
    for ls in lists:
        v = " ".join(str(x) for t in ls for x in t)
        streams.append(compress(v.encode("ascii"), 9).hex())
    return dict(
        tags=tags,
        whole=global_min,
        classes=answers,
        streams=streams,
        examples=list(certifications.values()),
        differences=[[int(j), q, t] for (j, q), t in sorted(delta.items())],
        calls=hit.cache_info().currsize,
    )


def run(times, inputs):
    started = perf_counter()
    hit.cache_clear()
    data = prepare()
    checks = []
    panels = []
    archive = []
    with TemporaryDirectory() as d:
        exe = build(d, "digits", HERE)
        times["prepare"] = perf_counter() - started
        for t in old.marks():
            start = perf_counter()
            s, v = protocol(t, data)
            raw = check_output([exe], input=s, text=True)
            a = decode(raw, data)
            archive.append([t[0], v, compress(raw.encode("ascii"), 9).hex()])
            checks.append(verify(t, data, a, v))
            panels.append(a)
            times[str(t[0])] = perf_counter() - start
    start = perf_counter()
    result = catalog(data, panels)
    times["optimization"] = perf_counter() - start
    return dict(readings=archive, verification=checks, **result)
