"""LX. Sharp adaptive report cost under adjacent height drift."""

from collections import defaultdict
from functools import cache
from itertools import product

from mpmath.ctx_iv import MPIntervalContext

from ..fiftynine.detune import LOG, ORD, PI, S
from .markedmotion import ledger, step
from .walkcells import save

COURSES = list(product(range(12), (-1, 1)))
CRITICAL = range(4, 8)
NOMINAL = "ABBABBCCBAAD"
FINE = "ABBAEEFGBAAD"
LEVELS = [1168, 974, 974, 1168, 908, 908, 572, 696, 974, 1168, 1168, 1260]


def view(word, i, d):
    return "".join(word[(i + d * t) % 12] for t in range(12))


def tree(word, budget, identify):
    # Complete candidate list. A prospective policy may use arbitrary
    # jumps, with no price on distance in this experiment.
    views = [view(word, *p) for p in COURSES]
    core = [
        sum(1 << j for j in range(12) if (i + d * j) % 12 in CRITICAL)
        for i, d in COURSES
    ]

    @cache
    def solve(states, mask):
        if any((core[i] | mask).bit_count() > budget for i in states):
            return None
        if (len(states) == 1 or not identify) and all(
            core[i] & ~mask == 0 for i in states
        ):
            return []
        if mask.bit_count() == budget:
            return None
        # A first query at zero is free as a convention by cyclic symmetry.
        for j in range(12 if mask else 1):
            if (mask >> j) & 1:
                continue
            cells = defaultdict(list)
            for i in states:
                cells[views[i][j]].append(i)
            branches = {}
            for symbol, group in cells.items():
                answer = solve(tuple(group), mask | 1 << j)
                if answer is None:
                    break
                branches[symbol] = answer
            else:
                return [j, branches]
        return None

    policy = solve(tuple(range(24)), 0)
    if policy is None:
        return None
    out = []
    for i, letters in enumerate(views):
        steps = []
        path = policy
        while path:
            k, branches = path
            steps.append(k)
            path = branches[letters[k]]
        assert len(steps) <= budget and all(
            j in steps for j in range(12) if core[i] >> j & 1
        )
        if identify:
            assert (
                sum(all(other[j] == letters[j] for j in steps) for other in views) == 1
            )
        out.append([list(COURSES[i]), steps])
    return out


def omissions(iv, log_slope, h):
    out = []
    for drop in CRITICAL:
        sites = [j for j in range(12) if j != drop]
        cases = []
        for row, pattern in zip(log_slope, ("11111101100", "10110110110"), strict=True):
            # Parity on the eleven remaining sites, in order.
            digits = pattern if drop >= 6 else pattern[:5] + "0" + pattern[6:]
            radii = [
                iv.mpf(LEVELS[j]) / 100 - row[j] - h * int(b)
                for j, b in zip(sites, digits, strict=True)
            ]
            assert all(0 < x < iv.ln(8) for x in radii)
            diffs = [
                abs(radii[(i + 1) % 11] - radii[i]) / ((sites[(i + 1) % 11] - j) % 12)
                for i, j in enumerate(sites)
            ]
            assert all(d < iv.mpf(469) / 1000 for d in diffs)
            cases.append([digits, max(int((d * 10**6).b) + 1 for d in diffs)])
        out.append([drop, cases])
    return out


def run():
    iv = MPIntervalContext()
    iv.dps = 35
    _, phases, _, slopes = ledger(iv, ORD)
    other = {}
    for phase in phases:
        if phase[1] < 24:
            for d in (-1, 1):
                key = tuple(phases[step(phase, j * d)] for j in range(3))
                assert key not in other
                other[key] = [*phase, d]
    assert len(other) == 96
    lv = {}
    rows = []
    for initial, sign in [(("W", 24), -1), (("V", 34), 1)]:
        row = []
        for j, letter in enumerate(NOMINAL):
            key = step(initial, j * sign)
            lv.setdefault(letter, phases[key])
            assert lv[letter] == phases[key]
            row.append(iv.ln(abs(slopes[key])))
        rows.append(row)
    assert len(set(lv.values())) == 4 and not set(lv.values()) & {k[0] for k in other}
    f = [u - v for u, v in zip(*rows, strict=True)]
    pi = iv.mpf([PI.lo, PI.hi]) / S
    L = iv.mpf([LOG.lo, LOG.hi]) / S
    h = iv.ln((pi + 2 * L) / (pi - 2 * L))
    sharp = f[6] - f[5]
    assert f[7] - f[6] > sharp and f[5] - f[4] > sharp > 0
    q = iv.exp(sharp / 6) * 10**9
    assert 1187719261 < q < 1187719262
    parity = [-1, 0, -1, -1, 1, 0, 0, -1, 1, 0, -1, -1]
    y = [v + j * h for v, j in zip(f, parity, strict=True)]
    assert all(abs(t) < iv.ln(8) for t in y)
    assert all(abs(y[j] - y[j - 1]) < sharp for j in range(12) if j != 6)
    assert 3 * iv.ln(iv.mpf(117) / 100) > iv.mpf(469) / 1000
    assert (
        len(set(zip(LEVELS, NOMINAL, strict=True)))
        == len(set(FINE))
        == len(set(zip(LEVELS, FINE, strict=True)))
    )
    assert len(set(LEVELS)) == len(set(FINE))
    low = omissions(iv, rows, h)
    assert tree(FINE, 6, False) is None
    proof = tree(NOMINAL, 7, True)
    assert proof
    return {
        "nominal": NOMINAL,
        "fine": FINE,
        "parity": parity,
        "levels_x100": LEVELS,
        "without_one": low,
        "nominal_policies": proof,
        "other_triples": len(other),
        "fine_core_above": 6,
    }


if __name__ == "__main__":
    save(run())
