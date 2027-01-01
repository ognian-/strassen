"""LXV. Paid sign calendars and joint thresholds on selected physical insurance witnesses."""

from itertools import combinations as choose

from ._write import emit
from .calibrationsmotion import S, old, solver, statistics


def signs():
    cases = {v[0]: v for v in old(60, "calibrationsreset")}
    out = []
    for row in old(61, "calibrationsflags"):
        if not row["dates"]:
            continue
        x, y, *_ = cases[row["x"]]
        H, D = statistics(x, y, cases[x][6], 32)
        for k, m, M, _ in row["dates"]:
            f = solver(H, D, M)
            out.append(
                [
                    k,
                    m,
                    [
                        f((2**32 - 1) ^ z) // (2 * D) - S
                        for z in [0, *[1 << i for i in range(32)]]
                    ],
                ]
            )
    return out


def examples():
    # The archived depth-one common price certifies a shared
    # shortest word on the whole residual of each selected tree.
    out = []
    for key, rows in old(64, "calibrationsloss").items():
        for q, _, row in rows["front"]:
            s, p, J, D, L, t, I, V, W = row
            if len(J) != 4 or len(set(J)) != 4 or t < 0:
                continue
            r = D.index(1)
            assert J[r] == t
            R = L[r]
            if (
                sorted(L) != [11, 11, 11, R]
                or R <= 29
                or V[I.index(t)][2] != p + 11 + p.bit_length()
            ):
                continue

            # The root cannot share with a shorter repair. For n other
            # readings use inline or its one common question. With root
            # present, a shared directory needs at least two words.
            def bills(B, J=J, D=D, p=p, R=R, t=t):
                lower = [i for i, j in enumerate(J) if j not in B and j != t]
                n = len(lower)

                def discount(a):
                    return min(a * 11, 11 + p.bit_length())

                a = 0 if t in B else R
                f = p + max(a, 11 * bool(n))
                g = p + max(
                    a, *[discount(sum(k == D[i] for i in lower)) for k in (2, 3)]
                )
                h = p + a + min(11 * n, 11 + p.bit_length() + p * bool(a))
                return [f, g, h]

            A = []
            for b in (1, 2):
                tuples = [
                    list(c) for i in range(b + 1) for c in choose(sorted(set(J)), i)
                ]
                records = [(B, bills(B)) for B in tuples]
                free, paid = [
                    [min(v[j] for B, v in records if (t in B) == z) for j in range(3)]
                    for z in (False, True)
                ]
                diff = [u - v for u, v in zip(free, paid, strict=True)]
                if b == 1:
                    assert diff == q and free == W
                    assert [bills([i]) for i in I] == V
                A.append([diff, records])
            out.append([key, s, p, J, D, L, t, A])
    print([(a[0], a[-1][0][0], a[-1][1][0]) for a in out], flush=True)
    return out


def run():
    return {"signs": signs(), "examples": examples()}


if __name__ == "__main__":
    emit(run)
