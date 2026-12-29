"""A marked, everywhere unramified base change of the crossed example."""

from collections import Counter
from itertools import product

from . import descent as d
from .excursion import mirror

F = tuple(product(range(17), repeat=2))
ONE = (1, 0)
ZERO = (0, 0)
D = (0, 1)
CHOSEN = (3, 7)
PANEL = {
    "00": (1, 0),
    "10": (6, 0),
    "01": (9, 0),
    "r2": (14, 8),
    "diagram": (3, 2),
    "b0": (0, 3),
    "b2": (6, 2),
    "11": (3, 0),
}


def polynomial(t, c=3, a=7):
    x, y = d.tm(t, t)
    return d.tm(
        d.tm((c, 0), (x, y)), d.tm((x - 3, y), (x + 3 - a * t[0], y - a * t[1]))
    )


def lifted(t, c, a):
    h = polynomial(t, c, a)
    return h == ZERO or d.tp(h, 72 if t[1] else 4) == ONE


def classify():
    out = {k: [(t, 0) for t in s] for k, s in d.cycles()["rational"].items()}
    out["r2"] = [
        (x, y)
        for x, y in F
        if 1 <= y <= 8 and all(d.legendre(x, y + i) == 1 for i in [-1, 0, 1])
    ]
    for z in F:
        t = d.tm(D, d.tm(z, z))
        if not (1 <= t[1] <= 8) or t == D:
            continue
        i, j = (d.quartic(z, v) for v in (1, 13))
        if (i + j) % 2:
            key = "diagram"
        elif i % 2:
            key = "b2"
        elif i == j:
            key = "b0" if i == 0 else "b1"
        else:
            continue
        choices = out.setdefault(key, [])
        if t not in choices:
            choices.append(t)
    return out


def census():
    types = classify()
    assert all(t in types[k] for k, t in PANEL.items())
    passing = []
    counts = Counter()
    for c, a in product([1, 3, 9, 10], range(17)):
        S = {k for k, L in types.items() if any(lifted(t, c, a) for t in L)}
        marked = {"00", "10", "01", "r2"} <= S
        price = {"diagram", "b2"} <= S and bool({"b0", "b1"} & S)
        counts[f"{int(marked)}{int(price)}"] += 1
        if marked and price:
            passing.append((c, a))
    assert CHOSEN in passing and len(passing) == 27
    return {"patterns": counts, "simultaneous": passing}


def points():
    h = {}
    for y in F:
        h.setdefault(d.tp(y, 4), []).append(y)
    chosen = {}
    for k, t in PANEL.items():
        w = polynomial(t)
        assert w != ZERO and len(h[w]) == 4
        y = min(h[w])
        assert t[1] or not y[1]
        chosen[k] = {"T": t, "y": y, "value": w}
    # Normalization at zero and infinity splits according to leading units.
    totals = []
    for ext in (1, 2):
        N = [v for v in F if ext == 2 or v[1] == 0]
        counts = Counter(d.tp(y, 4) for y in N)
        total = sum(counts[polynomial(t)] for t in N if t != ZERO)
        total += sum(d.tm(y, y) in ((7, 0), (3, 0)) for y in N)
        totals.append(total)
    assert totals[0] == 24
    return {
        "points": chosen,
        "counts": totals,
        "degree_two": (totals[1] - totals[0]) // 2,
    }


def base():
    for t in F:
        if t == ZERO:
            continue
        u = d.tm((3, 0), d.tp(t, 287))
        B = d.tm((6, 0), d.tp(t, 286))
        C = d.tm((6, 0), d.tp(u, 286))
        assert polynomial(u) == d.tm(d.tp(B, 4), polynomial(t))
        assert d.tm(C, B) == (4, 0)
    # A bad control. The common quadratic kills the geometric orientation.
    H = [g for g in d.G if sum(g) % 2 == 0]
    M = mirror(2, 1)
    assert len(H) == 16 and d.det(M) == -1
    assert all(d.cnj(M, d.rho(g)) == d.rho(g) for g in H)
    return {
        "genus": 5,
        "lift_order": 8,
        "control_geometric_order": len(H),
        "control_mirror": M,
    }


def run():
    return {"base": base(), "lifts": points(), "search": census()}
