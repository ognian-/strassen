"""Closing the actual transport and withholding one actual write."""

from collections import Counter
from functools import cache
from itertools import combinations, pairwise

from ..sixtyone.rightsets_inspect import exposure, guard, read, stock
from ._write import emit


def inspect():
    old = read("rightsets_rank", 60)["payment"]
    prior = read("rightsets_inspect", 61)
    W = [V for r, V in stock() if r == 7][26]
    scripts = []
    for m in range(64):
        order = (
            [i for i in range(6) if m >> i & 1]
            + [6]
            + [i for i in range(6) if not m >> i & 1]
        )
        scripts.append([a for i in order for a in old["blocks"][i]])
    starts = set()
    for T in scripts + prior["new"]:
        h = guard(W, T)
        assert T[h : h + 3] == [["p", 0, 14, 8], ["s", 1, 0, 0], ["x", 0, 16, 32]]
        starts.add(h)
    H = sorted(starts)
    assert H == prior["starts"] and 16 in H and 28 in H
    correction = [exposure(t) for _, s in prior["overlap"] for _, t in s]
    assert len(correction) == 326 and min(correction) == 8
    costs = []
    for k in range(3):

        @cache
        def plans(h, k=k):
            if h >= len(H):
                return [()]
            P = []
            for j in range(H[h] + k, H[h] + 8):
                P.extend(
                    (j, *p)
                    for p in plans(
                        next((i for i, a in enumerate(H) if a + k > j), len(H))
                    )
                )
            return [p for p in P if len(p) == min(map(len, P))]

        disjoint = []
        for a in H:
            if not disjoint or a + k > disjoint[-1] + 7:
                disjoint.append(a)
        P = plans(0)
        assert len(disjoint) == len(P[0])
        if not k:
            assert [list(p) for p in P] == prior["four"]
        costs.append(
            {
                "delay": k,
                "disjoint": disjoint,
                "count": len(P),
                "first": P[0],
                "last": P[-1],
            }
        )
    return {
        "panels": costs,
        "starts": H,
        "exposures": sorted(Counter(correction).items()),
        "control": old["control"],
    }


def close(walk):
    init = sorted(set(range(28)) - walk[0])
    S = [init.copy()]
    touches = []
    for a, b in pairwise(walk):
        (u,), (v,) = a - b, b - a
        R = S[-1].copy()
        j = R.index(v)
        touches.append(j)
        R[j] = u
        S.append(R)
    target = [init.index(v) for v in S[-1]]
    n = 0
    seen = set()
    for i in range(26):
        if i not in seen:
            n += 1
            while i not in seen:
                seen.add(i)
                i = target[i]
    P = list(range(26))
    old = init
    charges = []
    for j, R in zip(touches, S[1:], strict=True):
        k = P.index(target[j])
        P[k], P[j] = P[j], P[k]
        T = [R[P.index(i)] for i in range(26)]
        edits = sum(a != b for a, b in zip(T, old, strict=True))
        assert edits == 1 + (j != k)
        charges.append(edits)
        old = T
    assert old == init and charges.count(2) == 26 - n
    return charges


def layout(D):
    out = []
    spare = []
    for i in (0, 14):
        extra = [a for a in (i + 12, i + 13) if a not in D]
        for j in range(i, i + 12):
            out.append(extra.pop(0) if j in D else j)
        spare.append(extra)
    a, b = spare
    out.extend(a + b if b else a[::-1])
    assert set(out) == set(range(28)) - D
    return out


def fold():
    old = read("rightsets_hosts", 61)
    assert [a for a, q in old["roots"]] == [2] * 14 + [256] * 14
    S = {frozenset(D): layout(set(D)) for D in combinations(range(28), 2)}
    counts = Counter()
    for D, s in S.items():
        for u in D:
            for v in s:
                t = S[(D - {u}) | {v}]
                rows = sum(a != b for a, b in zip(s, t, strict=True))
                writes = rows + sum(
                    a // 14 != b // 14 for a, b in zip(s, t, strict=True)
                )
                counts[rows, writes] += 1
    assert sum(counts.values()) == 19656 and max(counts)[0] == 4
    charges = Counter()
    for y in (1, 14):
        D = {0, y}
        for u, v in combinations(S[frozenset(D)], 2):
            for w in (0, y):
                a = close([D, {0, u}, {w, v if w == 0 else u}, D])
                assert sum(a) == 3 + (w == 0)
                charges[sum(a)] += 1
    lengths = []
    for n in range(1, 27):
        a = close([{0, i} for i in range(1, n + 2)] + [{0, 1}])
        assert sum(a) == 2 * n
        lengths.append(a)
    return {
        "table": sorted(counts.items()),
        "triangles": sorted(charges.items()),
        "cycles": lengths,
        "spare": old["spare"],
        "bits": old["bits"],
    }


def run():
    return {"exposure": inspect(), "fold": fold()}


if __name__ == "__main__":
    emit(run)
