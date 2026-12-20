"""Four-letter order recovery, reusable probe slots, and current kernels."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations, product
from time import perf_counter

from ..chiral_pilot import bracket, matrix
from ..twentythree.pascal import indices, planner, price, recover, reduction, rows_for

ORDERS = list(permutations(range(4)))
SIGNS = [(-1) ** sum(x > y for x, y in combinations(w, 2)) for w in ORDERS]
PAIRS = list(combinations(range(4), 2))


def words(mu):
    def generate(m, word):
        for i, k in enumerate(m):
            if k:
                yield from generate(m[:i] + (k - 1,) + m[i + 1 :], (*word, i))
        if not any(m):
            yield word

    yield from generate(tuple(mu), ())


def current(mu):
    """Literal left comb on every active/owning/absent assignment."""
    W = list(words(mu))
    signs = [SIGNS[ORDERS.index(tuple(dict.fromkeys(w)))] for w in W]
    events = []
    for types in product(range(3), repeat=4):
        t, u = [
            sum(1 << j for j, k in enumerate(types) if test(k)) for test in (bool, lambda x: x == 2)
        ]
        mats = [matrix(t, u, j) for j in range(4)]
        left = right = nnz = 0
        for w, sign in zip(W, signs):
            v = mats[w[0]]
            for j in w[1:]:
                v = bracket(v, mats[j])
                if v == (0, 0, 0):
                    break
            nnz += int(v[1] != 0)
            if sign > 0:
                left += v[1]
            else:
                right += v[1]
        assert left == right
        if nnz:
            events.append([t, u, left, right, nnz])
    assert len(events) == 14
    return dict(content=mu, words=len(W), nonzero=events)


def schedule(rows):
    """Minimum slot pairs and epochs within the first four positions."""
    from functools import cache

    @cache
    def add(remaining, touched):
        if not remaining:
            return 0, ()
        choices = []
        for i in indices(remaining):
            x, y = PAIRS[i]
            M = 1 << x | 1 << y
            fresh = int(bool(touched & M))
            t, path = add(remaining ^ 1 << i, M if fresh else touched | M)
            choices.append((t + fresh, ((i, fresh),) + path))
        return min(choices)

    ranks = []
    for mask in range(1, 64):
        block = [r for i in indices(mask) for r in rows[i]]
        # An integer full-rank minor modulo this prime is also nonzero over Q.
        # All failed modular tests must still be eliminated over Q.
        piv = {}
        p = 10007
        for r in block:
            v = r.copy()
            for j, y in sorted(piv.items()):
                if v[j]:
                    z = v[j]
                    v = [(a - z * b) % p for a, b in zip(v, y)]
            j = next((i for i, x in enumerate(v) if x % p), None)
            if j is not None:
                z = pow(v[j], -1, p)
                piv[j] = [x * z % p for x in v]
                if len(piv) == 24:
                    break
        rank = 24 if len(piv) == 24 else len(reduction(block))
        resets, path = add(mask, 0)
        ranks.append((rank, resets, mask.bit_count(), mask, path))
    best = []
    for cap in range(4):
        rank, resets, count, mask, path = min(
            (r for r in ranks if r[1] <= cap), key=lambda r: (-r[0], r[2], r[1], r[3])
        )
        best.append([cap, rank, count, resets, path])
    return best


def content(mu, cases):
    idx = {v: i for i, v in enumerate(ORDERS)}
    one = [[0] * 24 for _ in range(4 * sum(mu))]
    pairs = [[[0] * 24 for _ in range(16)] for _ in PAIRS]
    triple = [[0] * 24 for _ in range(64)]
    total = [0] * 24
    for w in words(mu):
        j = idx[tuple(dict.fromkeys(w))]
        total[j] += 1
        for h, x in enumerate(w):
            one[4 * h + x][j] += 1
        for k, (a, b) in enumerate(PAIRS):
            pairs[k][4 * w[a] + w[b]][j] += 1
        triple[16 * w[0] + 4 * w[1] + w[2]][j] += 1
    R = len(reduction(one))
    assert R <= 18
    traces = clock_rows(mu, total)
    for z in range(1, 10):
        coeff = Fraction(1 + z)
        kernel = []
        for r in range(sum(mu), 0, -1):
            coeff *= Fraction(r, r + z)
            kernel.append(coeff)
        for a in range(4):
            assert traces[4 * (z - 1) + a] == [
                sum(kernel[h] * one[4 * h + a][j] for h in range(sum(mu))) for j in range(24)
            ]
    assert len(reduction(traces)) == R
    equal = len(set(mu)) == 1
    best = schedule(pairs)
    rows = triple if equal else [x for i, fresh in best[-1][-1] for x in pairs[i]]
    if equal:
        assert all(sum(a * b for a, b in zip(row, SIGNS)) == 0 for rows2 in pairs for row in rows2)
    piv = reduction(rows)
    assert len(piv) == 24
    checks = []
    for values in cases:
        readings = [sum(a * b for a, b in zip(row, values)) for row in rows]
        assert recover(piv, readings) == values
        checks.append([len(set(readings)), max(abs(v).bit_length() + 1 for v in readings)])
    return dict(
        content=mu, classes=total, one=R, pairs=best, threshold=3 if equal else 2, checks=checks
    )


def clock_rows(mu, total):
    rows = []
    for z in range(1, 10):
        block = [[0] * 24 for _ in range(4)]
        for i, w in enumerate(ORDERS):
            r = sum(mu)
            coeff = total[i]
            for a in w:
                coeff *= Fraction(r, r + z)
                block[a][i] = coeff * (mu[a] + z)
                r -= mu[a]
            assert sum(b[i] for b in block) == sum(mu) * total[i]
        rows.extend(block)
    return rows


def envelope(a, b):
    # Positive combinations (1-t)A+tB. Rescale to A+uB by u=t/(1-t).
    lines = sorted(set(zip(a, b)))
    cuts = {Fraction(0), Fraction(1)}
    for (x, y), (u, v) in combinations(lines, 2):
        d = (y - x) - (v - u)
        if d:
            t = Fraction(u - x, d)
            if 0 < t < 1:
                cuts.add(t)
    cuts = sorted(cuts)
    best = []
    regret = 0
    for t in sorted(cuts + [(u + v) / 2 for u, v in zip(cuts, cuts[1:])]):
        scores = [(1 - t) * x + t * y for x, y in zip(a, b)]
        winners = [i for i, s in enumerate(scores) if s == min(scores)]
        diff = min(scores) - (1 - t) * min(a) - t * min(b)
        regret = max(regret, diff)
        if not best or winners != best[-1][1]:
            best.append([str(t), winners])
    assert (regret == 0) == any(x == min(a) and y == min(b) for x, y in lines)
    return dict(interior=len(cuts) - 2, changes=best, defect=str(regret))


def rays():
    q, x = planner.population(23023, 16)
    batch = planner.batch(q + x)
    result = []
    examples = []
    cases = []
    for mode in (2, 3):
        data = [planner.intervene(batch, mode, i) for i in range(3)]
        charges = [rows_for(d) for d in data]
        for step in (1, 2):
            a, b = data[step - 1 : step + 1]
            A, B = charges[step - 1 : step + 1]
            masks = sorted({c for t in (a, b) for c, _ in planner.rows(t)[0] if c.bit_count() >= 4})
            for mask in masks:
                labels = tuple(indices(mask))[:4]
                orders = list(permutations(labels))
                bills = []
                for D, t in ((A, a), (B, b)):
                    v = [price(D, w) for w in orders]
                    assert v == [planner.direct(t, w) for w in orders]
                    assert v == [planner.direct(t, (w[0], w[0], *w[1:], *w)) for w in orders]
                    bills.append(v)
                vals = [y - x for x, y in zip(*bills)]
                assert vals == [price(B, w) - price(A, w) for w in orders]
                cases.append(vals)
                R = Counter()
                for k, v in A.items():
                    R[k] += 2 * v
                for k, v in B.items():
                    R[k] += 3 * v
                assert [price(R, w) for w in orders] == [2 * x + 3 * y for x, y in zip(*bills)]
                result.append(
                    dict(
                        mode=mode,
                        step=step,
                        mask=mask,
                        labels=labels,
                        bills=bills,
                        delta=vals,
                        ray=envelope(*bills),
                    )
                )
                # A pair of single-charge subfamilies from this actual batch.
                if not examples:
                    projected = {}
                    for key, v in sorted(R.items()):
                        if v > 0:
                            f = [price({key: 1}, w) for w in orders]
                            if any(f) and not all(f):
                                m = sum(1 << i for i, h in enumerate(f) if not h)
                                projected.setdefault(m, (key, v, f))
                    for (m, (k, u, f)), (n, (second_order, v, g)) in combinations(
                        projected.items(), 2
                    ):
                        if not m & n:
                            r = envelope([u * x for x in f], [v * x for x in g])
                            examples.append([mode, step, mask, k, second_order, u, v, r])
                            break
    assert cases
    return cases, result, examples


def run(times, inputs):
    begin = perf_counter()
    cases, steps, examples = rays()
    times["rays"] = perf_counter() - begin
    begin = perf_counter()
    checks = [content(mu, cases) for mu in combinations_with_replacement(range(1, 4), 4)]
    sharp = content((1, 2, 3, 4), cases)
    assert sharp["one"] == 18
    times["ranks"] = perf_counter() - begin
    begin = perf_counter()
    brackets = [current((r,) * 4) for r in (1, 2)]
    times["currents"] = perf_counter() - begin
    return dict(steps=steps, examples=examples, checks=checks, brackets=brackets, sharp=sharp)
