"""LXVI. Stock thresholds from actual witnesses and two-mark overlap prices."""

from collections import Counter
from itertools import combinations as choose

from ..sixtyone.calibrations import old
from ._write import emit


def fox():
    data = []
    for name, pop in old(64, "calibrationsloss").items():
        out = []
        for q, _, F in pop["front"]:
            word, p, J, _, L, t, I, V, _ = F
            if t < 0 or J.count(t) != 1:
                continue
            R = L[J.index(t)]
            if R <= 29:
                continue
            letters = sorted(set(J) - {t})
            used = []
            for w in (1, 2):
                P = []
                for root in (False, True):
                    B = []
                    for A in choose(letters, min(len(letters), w - int(root))):
                        L0 = [
                            l
                            for j, l in zip(J, L, strict=True)
                            if j not in A and j != t
                        ]
                        a = 0 if root else R
                        b = (
                            0
                            if not L0
                            else min(sum(L0), max(L0) + p.bit_length() + p * bool(a))
                        )
                        low = a + b
                        high = a + sum(L0)
                        if (
                            V[I.index(t)][2] == p + 11 + p.bit_length()
                            and len(L0) > 1
                            and max(L0) == 11
                        ):
                            high = min(high, a + 11 + p.bit_length() + p * bool(a))
                        B.append([low, high])
                    P.append([min(q) for q in zip(*B, strict=True)])
                used.append([P[0][0] - P[1][1], P[0][1] - P[1][0]])
            assert used[0][0] <= q[-1] <= used[0][1]
            out.append(
                [
                    q[-1] - used[1][1],
                    q[-1] - used[1][0],
                    len(J) - len(set(J)),
                    q,
                    word,
                    J,
                    L,
                    p,
                    used,
                ]
            )
        print(
            name,
            len(out),
            max(out),
            max((x for x in out if x[2]), default=None),
            flush=True,
        )
        data.append(out)
    return data


def pentagon():
    _, S, V, _, _ = old(65, "calibrationsgold")["marks"]
    out = {}
    for Q in choose(range(25), 4):
        # At most one translation in either direction is needed to
        # describe each support. Track losses leaving injectivity.
        if Q[0] != 0:
            break
        seen = {}
        for i, j in choose(range(20), 2):
            D = [x for x in Q if V[i][x] != V[j][x]]
            if not D:
                break
            for z in range(2):
                R = {divmod(x, 5)[z] + 5 * z for x in D}
                if len(R) == 1:
                    seen[next(iter(R))] = 1
        else:
            key = tuple(sum(i // 5 == j for i in seen) for j in range(2))
            out.setdefault(key, Q)
    hist = Counter()
    for omitted in range(5):
        S = [i * 6 for i in range(5) if i != omitted]
        for j in range(5):
            fibers = Counter(tuple(v[i] for i in S if i // 6 != j) for v in V)
            hist[omitted == j, max(fibers.values())] += 1
    print(out, hist, flush=True)
    return [[list(k), v] for k, v in sorted(out.items())], sorted(hist.items())


def run():
    return {"pentagon": pentagon(), "fox": fox()}


if __name__ == "__main__":
    emit(run)
