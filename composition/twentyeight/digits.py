"""Membership of pivots in one, some or all cheapest signed supports."""

from collections import Counter, defaultdict
from functools import lru_cache, reduce
from itertools import combinations
from operator import and_, or_
from time import perf_counter
from zlib import compress, decompress

from ..twentyseven import digits as prev
from .common import get
from .common_digits import certificate, clauses, hit, minimal

W = 44
LOW = (1 << W) - 1
SOME = LOW << W
ALL = LOW << (2 * W)
ARMS = (1, 2, 4, 8, 16, 32)
alias = prev.harmonics.aliases


@lru_cache(maxsize=16384)
def encode(menu):
    assert menu and not reduce(or_, menu) & ~LOW
    return menu[0] | reduce(or_, menu) << W | reduce(and_, menu) << (2 * W)


def prepaid(old):
    k, n, force, possible, _ = old["whole"][2][0][2]
    masks = [force | x for x in prev.bits(possible ^ force)]
    assert len(masks) == n == 2 and k == 17
    return masks


def maxima(m, c):
    if c & ~m:
        return (m,)
    return tuple(m ^ b for b in prev.bits(c))


@lru_cache(maxsize=256)
def requests(m, collapsed):
    return tuple(
        maxima(alias(m), alias(c)) if collapsed else maxima(m, c) for c in range(1, 64)
    )


@lru_cache(maxsize=128)
def weights(m, collapsed):
    w = Counter()
    for c, group in enumerate(requests(m, collapsed)):
        for j in group:
            w[j] += 1 << (3 * c)
    return tuple(sorted(w.items()))


def after(menus, m, collapsed):
    # A radix-eight digit stores the multiplicity of one menu in
    # one answer. A named deletion creates at most six maxima.
    counts = {}
    for j, w in weights(m, collapsed):
        t = menus[j]
        counts[t] = counts.get(t, 0) + w
    return tuple(sorted(counts.items()))


ALPHABET = sum(7 << (3 * (b - 1)) for b in ARMS)


def singles(post):
    return tuple((t, q & ALPHABET) for t, q in post if q & ALPHABET)


def read(old):
    data = prev.prepare()
    panels = []
    for marker, addresses, encoded in old["readings"]:
        actual = [84 - j if marker == 60 and j in (14, 70) else j for j in data[-1]]
        assert addresses == actual
        panels.append(prev.decode(decompress(bytes.fromhex(encoded)).decode(), data))
    return data, panels


@lru_cache(maxsize=1024)
def arms(signals, tag):
    # For arm i every proper stack omitting i can arise by deleting i
    # from a larger stack. The cleared address is public.
    by = defaultdict(dict)
    for k in tag:
        for i, (f, t) in enumerate(signals[k][:63]):
            by[f][t] = by[f].get(t, 0) | (63 ^ i)
    out = [set() for _ in range(6)]
    for group in by.values():
        for (u, m), (v, n) in combinations(group.items(), 2):
            for b in prev.bits(m & n):
                out[b.bit_length() - 1].add(encode(u) ^ encode(v))
    return tuple(minimal(s) for s in out)


@lru_cache(maxsize=2048)
def classes(signals, tag, maxsize=64):
    by = defaultdict(set)
    for k in tag:
        for i, (f, t) in enumerate(signals[k][:maxsize]):
            by[f].add(t)
    exact = set()
    shared = set()
    first = set()
    for group in by.values():
        if len(group) <= 1:
            continue
        names = {}
        pairs = []
        for t in sorted(group):
            pairs.append(
                (encode(t), sum(1 << names.setdefault(x, len(names)) for x in t))
            )
        a, b = clauses(pairs)
        exact.update(a)
        shared.update(b)
        first.update(x & LOW for x in a if x & LOW)
    return tuple(minimal(s) for s in (exact, shared, first))


def local(edges, allowed, paid):
    return certificate({x & allowed for x in edges if not x & paid})


@lru_cache(maxsize=32768)
def panels(group, prepaid):
    exact, shared, first = group
    options = [
        (LOW, 0),
        (SOME, 0),
        (ALL, 0),
        (SOME | ALL, 0),
        (LOW | SOME | ALL, 0),
        (SOME | ALL, prepaid[0]),
        (SOME | ALL, prepaid[1]),
        (LOW | SOME | ALL, prepaid[0]),
        (LOW | SOME | ALL, prepaid[1]),
    ]
    return [local(exact, x, b) for x, b in options] + [
        local(shared, LOW, 0),
        local(shared, -1, 0),
        local(first, LOW, 0),
    ]


@lru_cache(maxsize=1024)
def prediction(signals):
    before = defaultdict(list)
    counters = [0] * 4
    for k, line in enumerate(signals):
        menus = tuple(t for f, t in line)
        for j, (f, t) in enumerate(line):
            x = encode(t)
            raw = after(menus, j, False)
            real = after(menus, j, True) if k % 2 else raw
            if raw != real:
                counters[k // 2 * 2] += 1
                counters[k // 2 * 2 + 1] += singles(raw) != singles(real)
            before[f, x].append((k, j, raw, real, t))

    def failure(tag):
        failed = 0
        examples = {}
        for (f, x), vals in before.items():
            first = None
            same = {}
            for q, m, c, d, u in vals:
                if q not in tag:
                    continue
                if first is None:
                    first = q, m, c, d, u
                    same[m] = first
                    continue
                i, j, a, b, t = first
                flags = (
                    a != c and singles(a) != singles(c),
                    a != c,
                    b != d and singles(b) != singles(d),
                    b != d,
                    t != u,
                )
                for h, v in enumerate(flags):
                    if v and h not in examples:
                        failed |= 1 << h
                        examples[h] = [f, x, i, j, q, m]
                i, j, a, b, t = same.setdefault(m, (q, m, c, d, u))
                if 5 not in examples and a != c and singles(a) != singles(c):
                    failed |= 32
                    examples[5] = [f, x, i, j, q, m]
        return failed, examples

    return counters, [failure(tag) for tag in ((0, 2), (0, 1, 2, 3))]


def example(i, row, signals, status):
    f, x, k, m, q, n = row
    for u, j in ((k, m), (q, n)):
        assert signals[u][j][0] == f and encode(signals[u][j][1]) == x

    def answer(k, m, c):
        group = requests(m, i in (2, 3) and bool(k % 2))[c - 1]
        return sorted(signals[k][v][1] for v in group)

    c = (
        0
        if i == 4
        else next(
            b
            for b in (ARMS if i in (0, 2, 5) else range(1, 64))
            if answer(k, m, b) != answer(q, n, b)
        )
    )
    return [
        status,
        i,
        *row,
        c,
        signals[k][m][1],
        signals[q][n][1],
        answer(k, m, c) if c else [],
        answer(q, n, c) if c else [],
    ]


def run(times, inputs):
    started = perf_counter()
    hit.cache_clear()
    panels.cache_clear()
    old = get("digits")
    paid = tuple(prepaid(old))
    data, tables = read(old)
    times["read"] = perf_counter() - started
    started = perf_counter()
    ids = {}
    blocks = []
    arrangements = [
        ((0, 2), 64),
        ((1, 3), 64),
        ((0, 1, 2, 3), 64),
        ((0, 2), 63),
        ((0, 1, 2, 3), 63),
    ]
    overall = [[set() for _ in range(3)] for _ in arrangements]
    armsets = [[set() for _ in ARMS] for _ in range(2)]
    rowcodes = []
    samples = {}
    counters = [0] * 4
    for x, pair in enumerate(zip(*tables)):
        for j, indices in enumerate(data[3]):
            signals = tuple(
                tuple(prev.signals(stack, alias))
                for stack in (prev.expand(side, indices) for side in pair)
                for alias in (False, True)
            )
            numbers = []
            for h, (tag, m) in enumerate(arrangements):
                edges = classes(signals, tag, m)
                code = ids.setdefault(edges, len(ids))
                if code == len(blocks):
                    blocks.append(edges)
                numbers.append(code)
                if x:
                    for current, col in zip(overall[h], edges):
                        current.update(col)
            if not x:
                continue
            for dst, tag in zip(armsets, ((0, 2), (0, 1, 2, 3))):
                for g, s in zip(dst, arms(signals, tag)):
                    g.update(s)
            count, test = prediction(signals)
            counters = [a + b for a, b in zip(count, counters)]
            for r, (flags, examples) in enumerate(test):
                numbers.append(flags)
                for i, row in examples.items():
                    if (r, i) not in samples:
                        samples[r, i] = [x, j, *example(i, row, signals, r)]
            rowcodes.append(numbers)
    times["measure"] = perf_counter() - started
    started = perf_counter()
    all_cases = []
    for group in blocks:
        all_cases.append(panels(group, paid))
    summaries = []
    for i, edges in enumerate(overall):
        logs = Counter()
        for row in rowcodes:
            costs = [v[1][0] if v[1] else -1 for v in all_cases[row[i]]]
            logs[tuple(costs)] += 1
        static = panels(tuple(minimal(x) for x in edges), paid)
        summaries.append(
            {
                "fixed": static,
                "local": sorted(logs.items()),
                "impossible": [
                    sum(v for k, v in logs.items() if k[t] < 0) for t in range(12)
                ],
                "saved": sum(v for k, v in logs.items() if k[9] < k[11]),
            }
        )
    assert len(rowcodes) == 14110
    for i in [0, 2]:
        assert summaries[i]["impossible"][0] == 527 and summaries[i]["saved"] == 14
        assert list(summaries[i]["fixed"][11][1]) == old["whole"][2][0][2]
    predictions = [
        [
            [sum(bool(row[5 + i] >> q & 1) for row in rowcodes) for q in range(6)],
            sorted(Counter(row[5 + i] for row in rowcodes).items()),
        ]
        for i in range(2)
    ]
    times["solve"] = perf_counter() - started
    return {
        "prepaid": paid,
        "summary": summaries,
        "arms": [
            [panels((minimal(v), (), ()), paid)[:9] for v in [*seq, set.union(*seq)]]
            for seq in armsets
        ],
        "classes": all_cases,
        "predictions": predictions,
        "aliases": counters,
        "samples": list(samples.values()),
        "stream": compress(
            " ".join(str(x) for r in rowcodes for x in r).encode(), 9
        ).hex(),
    }
