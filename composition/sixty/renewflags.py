"""Renewing actual signed finite polarization corners and the line flags."""

import argparse
import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from random import Random

from ..fiftynine import _jacobiplanes as g

V = tuple(range(40))
T = tuple(range(3))
NONZERO = (1, 2)


def incidence():
    spaces = g.planes()
    points = sorted({min(x, g.neg(x)) for L in spaces for x in L if x != g.ZERO})
    tops = [tuple(i for i, L in enumerate(spaces) if x in L) for x in points]
    assert len(tops) == 40 and all(len(c) == 4 for c in tops)
    return spaces, points, tops


def functional(a, b):
    # First 40 columns hold basis signs, then one character bit.
    return (1 << a) ^ (1 << b) ^ (1 << 40)


def basis(rows):
    pivots = {}
    keep = []
    for i, v in enumerate(rows):
        while v:
            if v.bit_length() in pivots:
                v ^= pivots[v.bit_length()]
            else:
                pivots[v.bit_length()] = v
                keep.append(i)
                break
    return keep


def first_failure(edges, r):
    # Each edge is (plane,plane,point), one point loss removes a whole group.
    rows = [(functional(a, b), u) for a, b, u in edges]
    for missing in combinations(V, r):
        if len(basis(m for m, u in rows if u not in missing)) != 40:
            return missing
    return None


def mixed_failure(edges, p, q):
    """Announced plane deletions change the demand as well as availability."""
    for L in combinations(V, p):
        rows = [(functional(a, b), u) for a, b, u in edges if a not in L and b not in L]
        for U in combinations(V, q):
            if len(basis(m for m, u in rows if u not in U)) != 40 - p:
                return (L, U)
    return None


def matching(nbr, rand):
    """Integral permutation of a regular bipartite incidence relation."""
    owner = {}

    def add(u, visited):
        for v in nbr[u]:
            if v in visited:
                continue
            visited.add(v)
            if v not in owner or add(owner[v], visited):
                owner[v] = u
                return True
        return False

    order = list(V)
    rand.shuffle(order)
    for u in order:
        rand.shuffle(nbr[u])
        assert add(u, set())
    m = {u: v for v, u in owner.items()}
    for u in V:
        nbr[u].remove(m[u])
    return m


def rings(a, b):
    # Follow the two matchings alternately, projecting to the planes.
    other = {a[u]: (b[u], u) for u in V}
    out = []
    while other:
        cycle = []
        i = min(other)
        while i in other:
            j, u = other.pop(i)
            cycle.append((i, j, u))
            i = j
        assert i == cycle[0][0]
        out.append(cycle)
    return out


def plans(tops, limit=5000):
    """Search only for short witnesses. Verification uses the supplied edges alone."""
    rand = Random(6060)
    hits = Counter()
    for trial in range(1, limit + 1):
        nbr = [list(c) for c in tops]
        A, B = matching(nbr, rand), matching(nbr, rand)
        H = rings(A, B)
        if len(H) != 1:
            continue
        hits["tour"] += 1
        H = H[0]
        C, D = matching(nbr, rand), matching(nbr, rand)
        W = rings(C, D)
        if any(len(c) % 2 for c in W):
            continue
        hits["even"] += 1
        M = [e for c in W for e in c[::2]]
        N = [e for c in W for e in c[1::2]]
        full = H + M + N
        if first_failure(full, 3) is not None:
            continue
        hits["four"] += 1
        parity = {i: j % 2 for j, (i, _, _) in enumerate(H)}
        for U in (M, N):
            Q = H + U
            chords = [e for e in U if parity[e[0]] == parity[e[1]]]
            if len(chords) < 5 or first_failure(Q, 2) is not None:
                continue
            hits["three"] += 1
            for e, f in combinations(chords, 2):
                P = H + [e, f]
                if first_failure(P, 1) is None:
                    return [trial, dict(hits), H, U, N if U is M else M, [e, f]]
    raise RuntimeError(hits)


def normalize(x):
    return min(x, g.neg(x))


def flags(spaces, points, tops):
    """For each flag compute the actual stabilizer tests on its three cosets.

    Transport the quotient via one vector of another plane on this point.
    The upper-block parameter x occurs on the complementary dual only.
    """
    totals = Counter()
    seen = []
    for h, u in enumerate(points):
        for i in tops[h]:
            L = spaces[i]
            v = min(x for x in L if x != g.ZERO and normalize(x) != u)
            other = next(j for j in tops[h] if i != j)
            w = min(x for x in spaces[other] if g.omega(v, x) == 1)
            assert not g.omega(u, w)
            _, coord = g.oriented(L)
            det = g.sign(g.det(coord[u], coord[v]))
            seen.append([i, h, other, det, v, w])
            for a, d, b in product(NONZERO, NONZERO, T):
                U = g.action((a, 0), (u, v))
                X = g.action((b, d), (u, v))
                f = det * g.sign(g.det(coord[U], coord[X]))
                assert f == g.sign(a) * g.sign(d)
                for y, z in product(T, T):
                    W = g.action((a * y + b * z, d * z, d), (u, v, w))
                    assert g.omega(X, W) == 1 and not g.omega(U, W)
                    for j in T:
                        row = g.action((j,), (W,))
                        k = g.omega(v, row)
                        rest = g.add(row, g.action((-k,), (w,)))
                        assert k == j * d % 3 and rest in L
                        phase = -2 * k * g.omega(rest, w) % 3
                        assert phase == (-2 * z * j * j) % 3
                        totals[f, j, phase] += 3
    assert len(seen) == 160 and sum(totals.values()) == 160 * 324 * 3
    # Fresh sign law on this flag and character multiplier ±1.
    # A probe returns sign and the exponent of the active third root.
    tests = []
    for a, d, z in product(NONZERO, NONZERO, T):
        word = [
            ((a == 2) * r + (d == 2) * s) % 2 * 3 + (k * z) % 3
            for r, s, k in product(range(2), range(2), NONZERO)
        ]
        tests.append([a, d, z, word])
    separations = Counter()
    for i, j in combinations(range(len(tests)), 2):
        separations[len(set(zip(tests[i][-1], tests[j][-1], strict=True)))] += 1
    assert separations[8] > 0 and max(len(set(t[-1])) for t in tests) == 4
    return {
        "bases": seen,
        "cosets": sorted(totals.items()),
        "references": tests,
        "pairs": sorted(separations.items()),
    }


def verify_corners(spaces, tops):
    data = {L: g.oriented(L) for L in spaces}
    all_pairs = {(i, j): g.correction(spaces[i], spaces[j], data) for i in V for j in V}
    # Fixed signs on the actual incident pairs, with an independent vector-sum
    # test at every local triangle. Count exponents before changing character.
    corners = []
    table = Counter()
    from itertools import permutations

    for u, c in enumerate(tops):
        for i, j in combinations(c, 2):
            d, s = all_pairs[i, j]
            assert d == 1 and all_pairs[j, i] == (1, -s)
            corners.append((i, j, u, s))
        for i, j, k in permutations(c, 3):
            hist = [0] * 3
            for x in spaces[i]:
                for y in spaces[j]:
                    if g.add(x, y) in spaces[k]:
                        hist[2 * g.omega(x, y) % 3] += 1
            r = all_pairs[i, j][1] * all_pairs[j, k][1] * all_pairs[i, k][1]
            n, m, l = hist
            assert 2 * n == m + l and -3 * (l - m) * r == 18 * 3
            table[tuple(hist)] += 1
    assert len(corners) == 240 and sum(table.values()) == 960
    # Masks of all future requests, including transverse corners and gauge
    # changes on the seven actual generators.
    rows = [functional(i, j) for i, j, _, _ in corners]
    asked = [
        (1 << i) ^ (1 << j) ^ ((d % 2) << 40) for (i, j), (d, _) in all_pairs.items()
    ]
    actions = []
    for G in g.generators():
        move = []
        for i, L in enumerate(spaces):
            P = frozenset(g.action(v, G) for v in L)
            j = spaces.index(P)
            f = g.sign(g.det(*(data[P][1][g.action(x, G)] for x in data[L][0])))
            move.append([j, f])
            asked.append((1 << i) ^ (1 << j))
        for (i, j), (d, s) in all_pairs.items():
            a, f = move[i]
            b, t = move[j]
            assert all_pairs[a, b] == (d, s * f * t)
        actions.append(move)
    assert len(basis(rows + asked)) == 40
    return {"corners": corners, "sums": sorted(table.items()), "generators": actions}


def local():
    # Minimum distance on the four planes through a point, last bit t.
    rows = [(1 << i) ^ (1 << j) ^ 16 for i, j in combinations(range(4), 2)]
    out = []
    for delta in range(1, 13):
        if delta == 1:
            W = [1, 1, 1, 1, 0, 0]
        else:
            W = [
                delta // 2 + int(i == 0) * (delta % 2)
                for i, j in combinations(range(4), 2)
            ]
        weights = [
            sum(w * ((x & m).bit_count() % 2) for w, m in zip(W, rows, strict=True))
            for x in range(32)
            if x not in (0, 15)
        ]
        assert min(weights) == delta
        out.append([delta, W, sorted(Counter(weights).items())])
    return out


def run():
    spaces, points, tops = incidence()
    data = verify_corners(spaces, tops)
    data["flags"] = flags(spaces, points, tops)
    data["local"] = local()
    data["points"] = list(zip(points, tops, strict=True))
    trial, hits, H, M, N, chords = plans(tops)
    picks = basis(functional(i, j) for i, j, u in H + [chords[0]])
    assert len(picks) == 40
    panels = [[(H + chords)[k] for k in picks], H + chords, H + M, H + M + N]
    cuts, mix = [], []
    for t, P in enumerate(panels, 1):
        assert len(P) == [40, 42, 60, 80][t - 1]
        assert all(i != j and i in tops[u] and j in tops[u] for i, j, u in P)
        assert first_failure(P, t - 1) is None
        degrees = [[u for a, b, u in P if i in (a, b)] for i in V]
        assert min(map(len, degrees)) == t
        cuts.append([t, min(degrees, key=len)])
        for p in range(1, t):
            f = mixed_failure(P, p, t - 1 - p)
            mix.append([t, p, t - 1 - p, f])
    opposite = {i: j % 2 for j, (i, _, _) in enumerate(H)}
    same = [c for c in M if opposite[c[0]] == opposite[c[1]]]
    assert len(same) >= 5
    return data | {
        "discovery": [trial, hits],
        "panels": panels,
        "cuts": cuts,
        "mixed": mix,
        "same": same,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
