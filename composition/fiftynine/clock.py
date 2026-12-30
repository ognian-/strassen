"""Partial messages for the time-three example and other radial powers."""

from fractions import Fraction as F
from itertools import product
from math import prod

B = F(11, 14)
H = B + F(1, 14**3)
G = B * (1 - H)
A = 6 * G - 1
STAR = 5 * (1 - H) / (6 * G - H)


def exponent(u, alpha):
    """Duration exponent. A power equal to one needs a separate log check."""
    u, alpha = F(u), F(alpha)
    assert 0 <= u <= 5 and alpha >= 0
    if not u:
        return G

    # r >= c - d min(g,(1-h)r/u)  iff r >= both affine fixed points.
    def lower(c, d):
        return max(c - d * G, c * u / (u + d * (1 - H)))

    return min(F(1), max(G, lower(6 * G, 5), lower(6 * G - alpha, 5 - u)))


def at(u, alpha, flag):
    u, alpha = F(u), F(alpha)
    r = exponent(u, alpha)
    k = (1 - H) * r
    a = min(G, k / u) if u else G
    price = 6 * G - 5 * a + max(0, u * a - alpha)
    assert r == min(F(1), price)
    omega = F(0)
    if r == price == 1:
        omega = 5 / u - (not (alpha or flag))
    return {
        "u": u,
        "alpha": alpha,
        "flag": flag,
        "r": r,
        "epsilon": 2 * r,
        "retained": k,
        "grid_radius_power": a,
        "trigger_power": a * u,
        "raw_bill": price,
        "double_log_saving": omega,
    }


def trials(n, classes, p):
    """Compare every mark configuration; newest site has distance zero."""
    stats = [F(0)] * 4
    for marks in product((False, True), repeat=n):
        prob = prod(p if m else 1 - p for m in marks)
        last = next((i for i, v in enumerate(marks) if v), n)
        signal = last % classes if last < n else 0
        count = 0
        for i in range(signal, n, classes):
            count += 1
            if marks[i]:
                assert i == last
                break
        else:
            assert last == n
        for j, c in enumerate(
            (last == n, min(last + 1, n), count, 0 if last == n else count)
        ):
            stats[j] += prob * c
    assert stats[0] == (1 - p) ** n and stats[1] == (1 - stats[0]) / p
    assert stats[2] <= 1 + stats[1] / classes
    return {
        "n": n,
        "classes": classes,
        "p": p,
        "empty": stats[0],
        "suffix": stats[1],
        "trials": stats[2],
        "with_absence": stats[3],
    }


def placement():
    # Keep one repeated scale and q private scales. Cost if their best
    # index is bought, with the most recent repeated representative.
    q = 8
    groups = (
        (0,) * 24 + tuple(range(1, 9)),
        tuple(range(1, 9)) + (0,) * 24,
        (0,) * 12 + tuple(range(1, 9)) + (0,) * 12,
    )
    return [
        {
            "schedule": g,
            "expected_suffix": F(
                sum(
                    next(j + 1 for j, t in enumerate(g[::-1]) if t == i) for i in set(g)
                ),
                q + 1,
            ),
            "suffix_counts": [len(set(g[-j:])) for j in (1, 4, 8, 16, 24, 32)],
        }
        for g in groups
    ]


def run(times, inputs):
    selected = (F(0), F(1, 10), 1 - H, F(1, 4), (1 - H) / H, 1, 3, STAR, F(49, 10), 5)
    rows = []
    for u in selected:
        critical = A - (1 - H) * (5 - u) / u if u else -1
        high = exponent(u, F(1))
        full = min(G * u, (1 - H) * high)
        for a in sorted({F(0), max(0, critical), full / 2, full, 1 - H}):
            rows.append(at(u, a, False))
            if a == 0:
                rows.append(at(u, a, True))
    return {
        "gamma": G,
        "h": H,
        "excess": A,
        "critical": STAR,
        "rows": rows,
        "placement": placement(),
        "finite": [trials(9, m, p) for m in (1, 2, 4, 9) for p in (F(1, 3), F(1, 64))],
        "noise_margins": {
            "travel": H - B,
            "offset": H / 2 - F(3, 8),
            "lines": 1 + H / 2 - 2 * B * H,
            "plateau": B * H - F(1, 2),
            "inverse": H - F(1, 2),
        },
    }
