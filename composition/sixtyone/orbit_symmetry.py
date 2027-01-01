"""Non-diagonal cubic transport on the 20 integral rectangle coordinates."""

from collections import Counter
from itertools import product

import numpy as np
from sympy import Matrix

from ..fiftynine.addressjets import old
from .horizons import emit
from .orbit import P, V
from .orbit_lattice import CORNERS, cyclic, forms, orbit, period, smith
from .scroll_basis import G, action, transform
from .scroll_field import ETA, K, X, galois


def build():
    s = [[z / G for z in row] for row in action(0)]
    assert all(
        sum(a * b for a, b in zip(s[i], s[j])) == int(i == j)
        for i, j in product(range(5), repeat=2)
    )
    assert sum(s[i][i] for i in range(5)) == 1
    assert transform(s) == {q: 1 for q in ["xxa", "aaA", "AAb", "bbB", "xBB"]}
    h = 6 - G * (2 * ETA - 1)
    assert h == 12 - K(old(61, "orbit")["arithmetic"]["relative_factor"]["R"])
    pairs = {
        t: tuple(i for i in range(5) if L[i] == 2)
        for t, _, L in old(61, "scroll_chart")["weights"]
        if t % 3 == 1 and t != 22
    }
    assert (
        sorted(pairs) == [t for t in V if t % 3 == 1] and len(set(pairs.values())) == 10
    )

    def coeff(i, j, x, y):
        z = (
            (x - 1) % 5
            if (x + 1) % 5 == y
            else ((y - 1) % 5 if (y + 1) % 5 == x else None)
        )
        return (
            s[i][x] * s[j][y]
            + s[j][x] * s[i][y]
            - (2 * s[i][z] * s[j][z] if z is not None else 0)
        )

    return {
        k: {t: coeff(i, j, x, y) * h ** (P[t] - P[k]) for t, (i, j) in pairs.items()}
        for k, (x, y) in pairs.items()
    }


def transport(d, u):
    q = {s: sum(galois(u, t) * a for t, a in row.items()) for s, row in d.items()}
    assert all(q[s] == galois(q[1], s) for s in q)
    return q[1]


def verify(E, Q):
    d = build()
    a, b = [K(*f["u"]) for f in old(61, "scroll_normal")["families"]]
    seed = a - X ** (-2) * b
    sample = cyclic(period(seed.packet()))
    U = Matrix(sample.tolist())
    assert abs(U.det()) == 1
    B = np.array(U.inv().tolist(), np.int64)
    moved = np.column_stack(
        [period(transport(d, seed * X ** ((-19 * j) % 33)).packet()) for j in range(20)]
    )
    J = moved[list(CORNERS)] @ B
    assert np.array_equal(E @ J @ sample, moved)
    assert np.array_equal(J @ J, np.eye(20, dtype=np.int64))
    assert np.array_equal(J.T @ Q @ J, Q)
    assert np.abs(J).max() < 100
    for u in (a, b):
        assert np.array_equal(
            E @ J @ period(u.packet())[list(CORNERS)], period(transport(d, u).packet())
        )
    return J


def split(E, J, full):
    # Return in array coordinates after the cubic involution.
    action = E @ J
    reps = old(61, "orbit_lattice")["census"]["orbit_representatives"]
    short = {}
    for e, n, d in reps:
        out = orbit(e)
        assert len(out) == n
        short.update({x: tuple(d) for x in out})
    assert len(short) == 12540
    families = old(61, "orbit_lattice")["two_families"]["readings"]
    groups = []
    pending = set(short)
    while pending:
        e = min(pending)
        seen = {e}
        stack = [e]
        while stack:
            w = stack.pop()
            v = (action @ np.array([w[i] for i in CORNERS], np.int64)).tolist()
            cand = [w[-1:] + w[:-1], tuple(v)]
            if full:
                cand.extend(
                    [tuple(w[16 * i % 33] for i in range(33)), tuple(-x for x in w)]
                )
            for u in cand:
                if u not in seen:
                    seen.add(u)
                    stack.append(u)
        assert seen <= pending
        pending -= seen
        types = Counter(short[w] for w in seen)
        groups.append(
            [
                len(seen),
                [i for i, f in enumerate(families) if tuple(f) in seen],
                sorted(types.items()),
            ]
        )
    first = []
    for f in families:
        moved = action @ np.array(f)[list(CORNERS)]
        v = tuple(moved.tolist())
        assert tuple(smith(cyclic(v))[-5:]) == (3,) * 5
        first.append(v)
    return groups, first, short


def prices(E, J, short):
    """Classify the 380 shift orbits with and without retaining the first stock."""
    lab = {}
    keys = []
    for w in sorted(short):
        if w in lab:
            continue
        keys.append(w)
        for i in range(33):
            v = w[i:] + w[:i]
            assert v not in lab
            lab[v] = w
    assert len(lab) == len(short)
    graph = {}
    purchase = {}
    examples = {}
    for w in keys:
        B = np.array(
            [[w[(j - i) % 33] for i in range(33)] for j in CORNERS], dtype=np.int64
        )
        moved = J @ B
        moves = [lab[tuple(v)] for v in (E @ moved).T.tolist()]
        graph[w] = set(moves)
        if not short[w]:
            purchase[w] = None
            continue
        p = short[w][-1]
        M = p * Matrix(B[:, :20].tolist()).inv()
        assert all(x.is_Integer for x in M) and max(map(abs, M)) < 1000000
        debt = np.array(M.tolist(), np.int64) @ moved % p
        options = np.flatnonzero(debt.any(axis=0)).tolist()
        if p == 3:
            assert not options
        else:
            assert len(short[w]) == 1
        purchase[w] = len(options)
        if options:
            j = options[0]
            d = smith(np.column_stack([B[:, :20], moved[:, j]]))
            assert d == [1] * 20
            examples.setdefault(p, [w, j, short[moves[j]]])
    reach = {w: 0 for w in keys if not short[w]}
    frontier = set(reach)
    for step in range(1, len(keys)):
        frontier = {v for w in frontier for v in graph[w]} - set(reach)
        if not frontier:
            break
        reach.update({v: step for v in frontier})
    for w, edges in graph.items():
        assert all(w in graph[h] for h in edges)
    counts = Counter((short[w], reach.get(w, -1), purchase[w] or 0) for w in keys)
    return {
        "nonunits_replacement_purchases": sorted(counts.items()),
        "first_repairs": sorted(examples.items()),
    }


def run():
    E, _, Q = forms()
    J = verify(E, Q)
    groups, first, short = split(E, J, False)
    extra, _, _ = split(E, J, True)
    return {
        "matrix": J.tolist(),
        "images": first,
        "cyclic_sine": groups,
        "with_rotation_and_sign": extra,
        "price": prices(E, J, short),
    }


if __name__ == "__main__":
    emit(run)
