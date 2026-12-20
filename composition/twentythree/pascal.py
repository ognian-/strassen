"""Transverse observation orders for signed first-consumer price differences."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product
from time import perf_counter

from ..geometry import indices
from ..twentytwo import comparisons as planner
from ..twentytwo.pascal import alternating, transverse


def rows_for(t):
    gs, rs = planner.rows(t)
    z = Counter()
    for c, ids in gs:
        for f, values in rs:
            z[f, c] += sum(values[i] for i in ids)
    return z


def edit(first, last):
    d = rows_for(last)
    d.subtract(rows_for(first))
    return {k: x for k, x in d.items() if x}


def price(d, word):
    v = 0
    for (f, c), cost in d.items():
        for i in word:
            if c >> i & 1:
                v += cost
                break
            if f >> i & 1:
                break
    return v


def reduction(rows):
    """Over Q, keep a decoding expression in the original readings for each pivot."""
    n = len(rows[0])
    piv = {}
    for i, vector in enumerate(rows):
        v = list(map(Fraction, vector))
        y = Counter({i: Fraction(1)})
        for j, (other, h) in sorted(piv.items()):
            if v[j]:
                k = v[j]
                v = [a - k * b for a, b in zip(v, other)]
                for t, z in h.items():
                    y[t] -= k * z
        j = next((k for k, x in enumerate(v) if x), None)
        if j is None:
            continue
        piv[j] = ([x / v[j] for x in v], {t: z / v[j] for t, z in y.items() if z})
        if len(piv) == n:
            break
    return piv


def recover(piv, readings):
    x = [0] * len(piv)
    for j, (v, h) in sorted(piv.items(), reverse=True):
        x[j] = sum(a * readings[i] for i, a in h.items()) - sum(a * b for a, b in zip(x, v))
    return x


def content(mu, cases):
    words = sorted(set(permutations(tuple(i for i, n in enumerate(mu) for _ in range(n)))))
    codes = list(permutations(range(3)))
    first = [codes.index(tuple(dict.fromkeys(w))) for w in words]
    order = len(words[0]) - max(mu)
    sign = alternating(mu)
    kernel = [sign.get(w, 0) for w in words]
    data = []
    for r in range(order + 1):
        slots = list(combinations(range(5), r))
        groups = defaultdict(list)
        for k, w in enumerate(words):
            for s in slots:
                groups[s, transverse(w, s)].append(k)
        fibres = list(groups.values())
        if r < order:
            assert all(sum(kernel[i] for i in g) == 0 for g in fibres)
        else:
            assert set(g[0] for g in fibres if len(g) == 1) == set(range(len(words)))
        incidence = [[int(i in ids) for i in range(len(words))] for ids in fibres]
        compressed = [[sum(first[i] == j for i in ids) for j in range(6)] for ids in fibres]
        a, b = reduction(incidence), reduction(compressed)
        if len(b) < 6:
            # Give a nonzero invisible first-occurrence vector.
            free = next(j for j in range(6) if j not in b)
            x = [0] * 6
            x[free] = 1
            for j, (v, h) in sorted(b.items(), reverse=True):
                x[j] = -sum(u * t for u, t in zip(x, v))
            assert any(x) and all(sum(u * t for u, t in zip(x, v)) == 0 for v in compressed)
            invisible = list(map(str, x))
        else:
            invisible = []
        records = []
        collisions = Counter()
        for mode, step, labels, values in cases:
            co = [values[j] for j in first]
            obs = [sum(co[i] for i in ids) for ids in fibres]
            assert obs == [sum(u * v for u, v in zip(row, values)) for row in compressed]
            if len(b) == 6:
                assert recover(b, obs) == values
            if r == order:
                assert recover(a, obs) == co
            if r < order:
                altered = [x + y for x, y in zip(co, kernel)]
                assert altered != co and obs == [sum(altered[i] for i in ids) for ids in fibres]
            collisions[tuple(obs)] += 1
            records.append([mode, step, labels, len(set(co)), sum(abs(x) for x in obs)])
        data.append(
            dict(
                r=r,
                count=len(fibres),
                rank=len(a),
                restricted=len(b),
                invisible=invisible,
                distinct=len(collisions),
                checks=len(records),
            )
        )
    return dict(content=mu, words=words, alternating=kernel, observations=data)


def three_slots(mu):
    """Count first occurrence classes while retaining the first three slots."""
    codes = list(permutations(range(3)))
    rows = [[0] * 6 for _ in range(9)]

    def visit(remaining, seen, prefix):
        if not any(remaining):
            i = codes.index(seen)
            for h, j in enumerate(prefix):
                rows[3 * h + j][i] += 1
            return
        for j, n in enumerate(remaining):
            if n:
                rem = list(remaining)
                rem[j] -= 1
                visit(
                    rem,
                    seen if j in seen else (*seen, j),
                    prefix if len(prefix) >= 3 else (*prefix, j),
                )

    visit(mu, (), ())
    rank = len(reduction(rows))
    assert rank == 5 + int(len(set(mu)) != 1)
    if rank == 5:
        sign = [(-1) ** sum(x > y for x, y in combinations(c, 2)) for c in codes]
        assert all(sum(x * y for x, y in zip(row, sign)) == 0 for row in rows)
    return rank


def run(times, inputs):
    begin = perf_counter()
    q, x = planner.population(23023, 16)
    batch = planner.batch(q + x)
    times["batch"] = perf_counter() - begin
    begin = perf_counter()
    cases = []
    summaries = []
    for mode in (2, 3):
        stream = [planner.intervene(batch, mode, i) for i in range(3)]
        for step, (a, b) in enumerate(zip(stream, stream[1:]), 1):
            delta = edit(a, b)
            masks = sorted({c for t in (a, b) for c, _ in planner.rows(t)[0] if c.bit_count() >= 3})
            descriptors = []
            for mask in masks:
                labels = tuple(indices(mask))[:3]
                values = []
                for word in permutations(labels):
                    val = price(delta, word)
                    assert val == planner.direct(b, word) - planner.direct(a, word)
                    values.append(val)
                for mu in ((2, 2, 1), (3, 1, 1)):
                    expanded = tuple(h for h, n in zip(labels, mu) for _ in range(n))
                    for word in set(permutations(expanded)):
                        j = list(permutations(labels)).index(tuple(dict.fromkeys(word)))
                        assert planner.direct(b, word) - planner.direct(a, word) == values[j]
                cases.append([mode, step, labels, values])
                descriptors.append([mask, labels, values])
            summaries.append(
                dict(
                    mode=mode,
                    step=step,
                    terms=len(delta),
                    positive=sum(v > 0 for v in delta.values()),
                    negative=sum(v < 0 for v in delta.values()),
                    data=descriptors,
                )
            )
    times["planner"] = perf_counter() - begin
    begin = perf_counter()
    checks = [content(mu, cases) for mu in [(2, 2, 1), (3, 1, 1)]]
    times["transverse"] = perf_counter() - begin
    begin = perf_counter()
    controls = [[mu, three_slots(mu)] for mu in product(range(1, 5), repeat=3)]
    times["first_three"] = perf_counter() - begin
    return dict(steps=summaries, checks=checks, controls=controls)
