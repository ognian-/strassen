"""One real command table for all punctures and one selectively protected quote."""

from collections import Counter
from functools import reduce
from itertools import combinations

from ..sixtythree.rightsets_signal import checks, lock, rates, read
from ._write import emit


def cover5():
    # Minimum size of a union of one-error balls with hitting number at
    # least four. A cap of sixteen rules out one half of a 5-bit joint code.
    B = [sum(1 << j for j in range(32) if (j ^ i).bit_count() <= 1) for i in range(32)]
    counts = Counter()

    def trial(U, b, S):
        counts[U.bit_count()] += 1
        # A hitting set may use any received word.
        a = next(i for i in range(32) if U >> i & 1)
        assert any(
            not (U & ~(B[i] | B[j] | B[k]))
            for i in range(32)
            if B[a] >> i & 1
            for j in range(32)
            for k in range(j + 1, 32)
        )
        for i in range(b, 32):
            T = S | B[i]
            if T.bit_count() <= 16:
                trial(U | 1 << i, i + 1, T)

    trial(1, 1, B[0])
    return sorted(counts.items())


def masks():
    out = []
    rows = read("rightsets_receipt", 62)["cuts"]["records"]
    for i, j, A, _ in rows:
        for r in range(32):
            L = [k for k, t in enumerate(A, 6) if (r ^ t).bit_count() <= 1]
            if not L:
                continue
            bad = frozenset([*L[:-1], i, j])
            out.append((i, j, r, r in A, bad))
    return out


def commands():
    F = masks()
    sets = []
    for shared in (False, True):
        Q = {a for i, j, r, t, a in F if t or not shared}
        counts = Counter()
        for k in range(1, 5):
            for S in combinations(range(6, 17), k):
                if not any(set(S) <= A for A in Q):
                    counts[k] += 1
        assert min(counts) == 4
        sets.append(sorted(counts.items()))
    winners = [
        s
        for s in combinations(range(6, 17), 4)
        if all(not A.issuperset(s) for i, j, r, t, A in F)
    ]
    Y = winners[0]
    codes = []
    for dual in (False, True):
        for erasure in (False, True):
            b = 2 + dual
            n = b + 1 if erasure else b + 3
            patterns = [3, 5, 6]
            W = [
                v
                | (
                    (
                        v.bit_count() % 2
                        if erasure
                        else reduce(
                            int.__xor__,
                            (patterns[j] for j in range(b) if v >> j & 1),
                            0,
                        )
                    )
                    << b
                )
                for v in range(1 << b)
            ]
            assert (
                min((a ^ b).bit_count() for a, b in combinations(W, 2)) == 3 - erasure
            )
            rec = {}
            used = Counter()
            for i, j, r, t, A in F:
                u = next(k for k in range(4) if Y[k] not in A)
                for d in range(1 + dual):
                    m = W[u + 4 * d]
                    used[d, Y[u]] += 1
                    for k in range(-1, n):
                        z = (
                            (k, m & ~(1 << k))
                            if k >= 0 and erasure
                            else (-1, m ^ (1 << k) if k >= 0 else m)
                        )
                        assert rec.setdefault(z, (d, Y[u])) == (d, Y[u])
            codes.append([dual, erasure, n, W, sorted(used.items())])
    small = [
        L
        for L in combinations(range(16), 4)
        if all(any((a ^ i).bit_count() <= 1 for a in L) for i in range(16))
    ]
    pairs = {tuple(sorted(q)) for L in small for q in combinations(L, 2)}
    assert len(pairs) == 120
    return {
        "counts": sets,
        "all": winners,
        "placements": len(F),
        "codes": codes,
        "domination": len(small),
        "halves": cover5(),
    }


def grants():
    _, _, raw, tapes, ids = next(v for v in read("swapstreams") if v[0] == "burst")
    groups = Counter(ids)
    data = [(len(w), bytes.fromhex(v)) for w, v in raw]
    result = []
    for posted in (False, True):
        for variable in (True, False):
            T = [checks(data, v, variable) for v in tapes]
            P = sorted({rates(k, variable)[0] for k in range(4)})
            f = max(
                4 + (4 if posted and variable else q) - b
                for v in T
                for _, _, _, q, b, _, _ in v[:3]
            )
            V = Counter()
            cover = Counter()
            reach = Counter()
            blind = Counter()
            for i, v in enumerate(T):
                gross = 0
                paid = []
                for t, (_, _, saved, q, b, e, p) in enumerate(v, 1):
                    gross = max(gross, 4 + (4 if posted and variable else q) - b)
                    if t < 3:
                        continue
                    if t == 3:
                        reach[gross, e, q, bool(saved)] += groups[i]
                    if gross > f:
                        break
                    paid.append([max(0, lock(e, h if p else 0, f) - e) for h in P])
                d = int(posted and variable and v[2][-2] == 1)
                for k, h in enumerate(P):
                    grant = paid[d][k]
                    if variable and h == 3 and v[2][-2] == -1:
                        assert grant == 8
                        assert max(0, -v[2][-2]) == 1
                    blind[h, d + 3, grant] += groups[i]

                    best = min(s[k] for s in paid)
                    V[h, best] += groups[i]
                    when = next((d for d, s in enumerate(paid, 3) if s[k] <= 7), 0)
                    cover[h, when] += groups[i]
                    if not when:
                        assert h == 3 and v[2][-2] == -1
                assert len(P) * groups[i] > 0
            result.append(
                {
                    "face": f,
                    "posted": posted,
                    "variable": variable,
                    "reach": sorted(reach.items()),
                    "blind": sorted(blind.items()),
                    "best": sorted(V.items()),
                    "cover": sorted(cover.items()),
                }
            )
    return result


def run():
    return {"commands": commands(), "grants": grants()}


if __name__ == "__main__":
    emit(run)
