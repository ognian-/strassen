"""LX. Joint height across physical offsets of the sixth-order walk."""

from collections import defaultdict
from functools import cache
from itertools import combinations

from mpmath.ctx_iv import MPIntervalContext

from ..fiftynine.detune import FAST, LOG, ORD, PI, S, histories
from ..fiftysix.sixthjet import gap, profile
from .markedclock import derivative, enclosing, line
from .walkcells import save


def ledger(iv, clock):
    pi = iv.mpf([PI.lo, PI.hi]) / S
    L = iv.mpf([LOG.lo, LOG.hi]) / S
    K = 8 + 4 * pi**2
    C = K * (1 + pi / 2) - pi**3 / 12
    phases = {}
    cohorts = defaultdict(list)
    slopes = {}
    values = {}
    for tag, words in zip("WV", histories(clock), strict=True):
        for j, w in enumerate(words):
            key = (tag, j)
            f = profile([x * (-1) ** m for x, _, m in w])[1:3]
            cohorts[f].append(key)
            phases[key] = f
            a, b = derivative(w)
            slope = (
                C * a.numerator / a.denominator + K * b.numerator / b.denominator
            ) * L
            values[key] = slope
            if clock == ORD:
                assert abs(slope) > 0
                slopes[key] = line(a, b)
    for (a, b), (c, d) in combinations(cohorts, 2):
        gap(a - c, b - d)
    return list(cohorts.values()), phases, slopes, values


def step(k, d=1):
    tag, j = k
    return (tag, j // 12 * 12 + (j + d) % 12)


def collision_sets(phases, hidden, offset):
    results = defaultdict(list)
    for k, F in phases.items():
        for d in (-1, 1) if hidden else (1,):
            k2 = step(k, d * offset)
            results[F, phases[k2]].append((k, d))
    return [v for v in results.values() if len(v) > 1]


def first(hidden, phases, values):
    groups = collision_sets(phases, hidden, 1)
    jobs = defaultdict(list)
    for group in groups:
        for (u, s), (v, t) in combinations(group, 2):
            a, b = values[u], values[step(u, s)]
            c, d = values[v], values[step(v, t)]
            if abs(a) + abs(b) > abs(c) + abs(d):
                a, b, c, d = c, d, a, b
            # Either column gives a lower bound, even if the two norms are equal.
            determinant = abs(a * d - b * c)
            ratio = abs((c if a > 0 else -c) + (d if b > 0 else -d)) / (abs(a) + abs(b))
            score = determinant / (abs(a) + abs(b))
            assert score > 0
            entry = (score, ratio, [*u, s, *v, t])
            jobs["oriented"].append(entry)
            if u != v:
                jobs["phase"].append(entry)
            if u[0] != v[0]:
                jobs["word"].append(entry)
    out = {}
    for field, cases in jobs.items():
        cases.sort(key=lambda t: float(t[0].a))
        q, x, p = cases[0]
        assert 1 < x < 8
        lo, hi = enclosing(q, 10**8)
        assert all(t[0] * 10**8 > lo for t in cases)
        out[field] = {
            "pair": p,
            "height_ratio": enclosing(x),
            "cost_1e8": [lo, hi],
            "ties": len(cases),
        }
    return out


def resonance(phases):
    # One physical offset costs one step. At exact resonance start anywhere.
    record = []
    for r in range(1, 7):
        seen = defaultdict(set)
        for k in phases:
            seen[tuple(phases[step(k, i)] for i in range(r))].add(k[0])
        record.append(sum(len(v) > 1 for v in seen.values()))
    names = {f: j for j, f in enumerate(dict.fromkeys(phases.values()))}
    laws = {k: [names[phases[step(k, i)]] for i in range(12)] for k in phases}

    def split(S, i):
        cells = defaultdict(list)
        for k in S:
            cells[laws[k][i]].append(k)
        return tuple(tuple(L) for L in cells.values())

    def distance(i, j):
        return min(abs(i - j), 12 - abs(i - j))

    @cache
    def best(S, i, r):
        if len({k[0] for k in S}) == 1:
            return (0, None)
        if not r:
            return (99, None)
        choices = []
        for j in range(12):
            groups = split(S, j)
            if len(groups) >= 2:
                choices.append(
                    (distance(i, j) + max(best(y, j, r - 1)[0] for y in groups), j)
                )
        return min(choices, default=(99, None))

    answer = []
    X = split(phases, 0)
    for r in range(1, 7):
        fixed = None
        for n in range(r + 1):
            for U in combinations(range(1, 12), n):
                if n + 1 > r:
                    continue
                if fixed and U and U[-1] >= fixed[-1]:
                    continue
                A = {
                    tuple(law[i] for i in (0, *U))
                    for k, law in laws.items()
                    if k[0] == "W"
                }
                if not any(
                    tuple(law[i] for i in (0, *U)) in A
                    for k, law in laws.items()
                    if k[0] == "V"
                ):
                    fixed = [0, *U]
        costs = [best(y, 0, r - 1) for y in X]
        moves = max(c[0] for c in costs)
        answer.append(
            [
                r,
                fixed,
                None if moves >= 99 else moves,
                [c[1] for c in costs if c[1] is not None],
            ]
        )

    @cache
    def reveal(S, i, r, b):
        if len({k[0][0] for k in S}) == 1:
            return 0
        if not b:
            return max(
                best(tuple(k for k, d in S if d == z), i * z % 12, r)[0]
                for z in (-1, 1)
                if any(d == z for _, d in S)
            )
        if not r:
            return 99
        choices = []
        for j in range(12):
            cells = defaultdict(list)
            for k, d in S:
                cells[laws[k][j * d % 12]].append((k, d))
            if len(cells) >= 2 or j == i:
                choices.append(
                    distance(i, j)
                    + max(reveal(tuple(U), j, r - 1, b - 1) for U in cells.values())
                )
        return min(choices)

    delay = {}
    for r in range(2, 6):
        delay[r] = []
        for b in range(1, r + 1):
            cost = max(
                reveal(tuple((k, d) for k in U for d in (-1, 1)), 0, r - 1, b - 1)
                for U in X
            )
            delay[r].append(cost if cost < 99 else None)
    return record, answer, delay


def run():
    iv = MPIntervalContext()
    iv.dps = 35
    groups, phases, lines, slopes = ledger(iv, ORD)
    active = [v for v in groups if len(v) > 1]
    records = [[list(k), lines[k]] for group in active for k in group]
    assert len({tuple(v) for _, v in records}) == len(records) == 32
    largest = max(active, key=len)
    assert all(slopes[k] < 0 for k in largest)
    lower = abs(slopes["W", 31])
    hi = abs(slopes["V", 35])
    assert all(lower <= abs(slopes[k]) or k == ("W", 31) for k in largest)
    assert all(hi >= abs(slopes[k]) or k == ("V", 35) for k in largest)
    assert hi * slopes["W", 35] / slopes["W", 34] < 8 * lower
    assert 1 < slopes["W", 35] / slopes["W", 34] < slopes["V", 24] / slopes["W", 34] < 2
    independent = []
    for j in range(12):
        v, w = step(("W", 24), j), step(("V", 34), -j)
        assert phases[v] == phases[w]
        ratio = slopes[v] / slopes[w]
        assert 1 < 8 * ratio and ratio < 8
        independent.append(enclosing(ratio, 10**6))
    _other, F, _probes, _results = ledger(iv, FAST)
    assert not collision_sets(F, True, 1)
    return {
        "cohorts": active,
        "projective": records,
        "spread": enclosing(hi / lower),
        "neighbor": enclosing(slopes["W", 35] / slopes["W", 34]),
        "known": first(False, phases, slopes),
        "hidden": first(True, phases, slopes),
        "reversed_ratios_millionths": independent,
        "resonant": resonance(phases),
    }


if __name__ == "__main__":
    save(run())
