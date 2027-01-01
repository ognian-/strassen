"""Five overlapping binary balls implement an advance puncture choice."""

from collections import Counter
from itertools import combinations

from ..sixtyfour.rightsets_steer import masks, read
from ._write import emit

CENTRES = (0, 1, 7, 14, 10)
PALETTES = ((6, 12, 10, 7, 16), (6, 9, 8, 14, 13))


def proof5():
    # At most sixteen received words on this destination. Translate a sent
    # centre to zero and extend in increasing order.
    B = [sum(1 << j for j in range(32) if (j ^ i).bit_count() <= 1) for i in range(32)]
    counts = Counter()

    def visit(U, n, V):
        counts[U.bit_count()] += 1
        assert any(
            not U & ~(B[i] | B[j]) for i in range(32) if B[i] & 1 for j in range(32)
        )
        for j in range(n, 32):
            if (V | B[j]).bit_count() <= 16:
                visit(U | 1 << j, j + 1, V | B[j])

    visit(1, 1, B[0])
    return sorted(counts.items())


def table(R):
    S = [{a, b} for a, b in zip(R, R[1:] + R[:1], strict=True)]
    V = []
    for j in range(16):
        options = set(R)
        for i, Q in zip(CENTRES, S, strict=True):
            if (i ^ j).bit_count() <= 1:
                options &= Q
        V.append(min(options))
    for i, Q in zip(CENTRES, S, strict=True):
        assert {V[j] for j in range(16) if (j ^ i).bit_count() <= 1} == Q
    return V


def run():
    F = masks()
    P = sorted({(i, j) for i, j, r, t, A in F})
    R = [table(p) for p in PALETTES]
    E = [
        [[Z[j] for j in range(16) if (i ^ j).bit_count() <= 1] for i in CENTRES]
        for Z in R
    ]
    counts = [0, 0]
    plan = []
    for x, y in P:
        local = [(r, t, A) for i, j, r, t, A in F if (i, j) == (x, y)]
        # All safety decisions are indexed by the pair, before either receipt
        # or its true source is known.
        flags = []
        V = None
        for b in (0, 1):
            codes = []
            for r, t, A in local:
                z = next(
                    (
                        v
                        for v, Q in zip(CENTRES, E[b], strict=True)
                        if not A.intersection(Q)
                    ),
                    None,
                )
                if z is None:
                    break
                codes.append([r, z])
            else:
                flags.append(b)
                if V is None:
                    V = codes
        assert flags
        counts[flags[0]] += 1
        plan.append([x, y, flags, V])
    lower = []
    for shared in (False, True):
        M = {s: 0 for s in combinations(range(6, 17), 2)}
        for i, j, r, t, A in F:
            if t or not shared:
                for s in combinations(sorted(A), 2):
                    M[s] |= 1 << P.index((i, j))
        bad, S, T = min(
            ((v & w).bit_count(), s, t) for s, v in M.items() for t, w in M.items()
        )
        assert bad > 0
        lower.append(
            [shared, S, T, bad, [p for q, p in enumerate(P) if (M[S] & M[T]) >> q & 1]]
        )
    separate = []
    rows = read("rightsets_receipt", 62)["cuts"]["records"]
    for shared in (False, True):
        M = {s: 0 for s in combinations(range(6, 17), 2)}
        for e, (i, j, H, _) in enumerate(rows):
            for r in range(32):
                L = [q for q, w in enumerate(H, 6) if (r ^ w).bit_count() <= 1]
                if L and (not shared or r in H):
                    for s in combinations(sorted({i, j, *L[:-1]}), 2):
                        M[s] |= 1 << e
        v, S, T = min(
            ((v & w).bit_count(), s, t) for s, v in M.items() for t, w in M.items()
        )
        assert v > 0
        separate.append(
            [shared, S, T, v, [j for j in range(len(rows)) if (M[S] & M[T]) >> j & 1]]
        )
    return {
        "old": read("rightsets_steer", 64)["commands"]["codes"],
        "centres": CENTRES,
        "tables": R,
        "counts": counts,
        "plans": plan,
        "small": lower,
        "separate": separate,
        "cube": proof5(),
    }


if __name__ == "__main__":
    emit(run)
