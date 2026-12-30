"""Prices and information of a late spare across the actual residual banks."""

from functools import cache
from itertools import combinations

from ..fiftyfour._reserve import TABLE, P
from ..fiftysix.sparebits import TRI, U, allowed, det
from ..fortyseven.common import past


def ann(A):
    """Right annihilator by integer row elimination with column pivoting."""
    b = [list(row) for row in A]
    p = list(range(8))
    prev = 1
    for i in range(7):
        k = next((k for k in range(i, 8) if b[i][k]), None)
        if k is None:
            return []
        for row in b:
            row[i], row[k] = row[k], row[i]
        p[i], p[k] = p[k], p[i]
        z = b[i][i]
        for j in range(i + 1, 7):
            for r in range(i + 1, 8):
                b[j][r] = (z * b[j][r] - b[j][i] * b[i][r]) // prev
        prev = z
    x = [0] * 7 + [prev]
    for i in reversed(range(7)):
        x[i] = -sum(x[k] * b[i][k] for k in range(i + 1, 8)) // b[i][i]
    y = [x[p.index(j)] for j in range(8)]
    assert all(not sum(a * h for a, h in zip(row, y, strict=True)) for row in A)
    return y


@cache
def extend(key):
    result = (1 << len(P)) - 1
    for A in TABLE["systems"]:
        n = ann([A[i] for i in key])
        if not n:
            return 0
        result &= sum(
            1 << j
            for j, row in enumerate(A)
            if sum(a * h for a, h in zip(row, n, strict=True))
        )
    return result


def trials(labels, pairs):
    def ext(t):
        return extend(tuple(labels[i] for i in U if i not in t))

    allspare = [i for i in range(len(P)) if i not in labels]
    allbits = 1 << len(P)  # skip
    allbits |= sum(1 << i for i in allspare)
    repair = {}
    for t in TRI:
        a = 0
        for i in U:
            if i not in t:
                z = ext(t + (i,))
                assert bool(z >> labels[i] & 1) == allowed(t)
                a |= z
        repair[t] = allbits if allowed(t) else a & allbits
    # Public third lost name, exact failure flags mandatory. One-bit read
    # precisely for distinct outcomes or incompatible successful decisions.
    raw = []
    for T, hidden in pairs:
        assert allowed(T) and all(set(h) <= set(T) for h in hidden)
        scenarios = []
        for w in U:
            scores = [repair[tuple(sorted(h + [w]))] for h in hidden if w not in h]
            if not scores:
                continue
            common = 0
            if len(scores) == 2:
                common = ext(T + [w]) & allbits
                assert not common & ~(scores[0] & scores[1])
            scenarios.append((scores, common))
        fees = []
        for s in [len(P)] + allspare:
            fails = bits = 0
            for z, c in scenarios:
                hit = sum(h >> s & 1 for h in z)
                fails += len(z) - hit
                if len(z) == 2 and hit and not c >> s & 1:
                    bits += 2
            fees.append((fails, bits, s))
        raw.append(fees)
    prices = list(P) + [0]

    def score(V):
        return sum(a for a, b, s in V), sum(b for a, b, s in V)

    fixed = list(zip(*raw, strict=True))
    assert score(fixed[0])[0] == 255
    frontier = []
    for cap in sorted({prices[s] for a, b, s in raw[0]}):
        early = min((score(V), V[0][2]) for V in fixed if prices[V[0][2]] <= cap)
        late = [min(t for t in group if prices[t[2]] <= cap) for group in raw]
        assert score(late) <= early[0]
        if not frontier or (early[0], score(late)) != frontier[-1][1:3]:
            frontier.append(
                (cap, early[0], score(late), early[1], [t[2] for t in late])
            )
    # Cross-check an actual new row in each stored tariff by determinants.
    for s in {i for row in frontier for i in [row[3]] + row[4]} - {len(P)}:
        key = tuple(labels[:7])
        assert bool(extend(key) >> s & 1) == all(
            det([A[i] for i in key + (s,)]) for A in TABLE["systems"]
        )
    return frontier


def run(times=None, inputs=None):
    a = past(56, "sparebits")
    assert a["label tree"][:2] == [9, 45]
    pairs = a["third"]["pairs"]
    assert sorted(tuple(p) for t, V in pairs for p in V) == list(combinations(U, 2))
    ans = [trials(x, pairs) for x, F in a["banks"]]
    n = extend.cache_info().currsize
    extend.cache_clear()
    return {"fronts": ans, "normals": n, "skip": len(P)}
