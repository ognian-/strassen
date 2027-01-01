"""Price any optional physical leaves by the axes of the eight unavoidable parents."""

from collections import Counter
from itertools import product

import numpy as np

from ..fiftynine._triangle import Q, S, box, eligible, nonzero
from ..fiftynine.nine import BASE, local, unique
from ..fiftyseven.choicesbase import past
from ._write import emit


def cards():
    words = list(product(Q, repeat=3))
    W = np.array(words)
    R = np.array([(S[x] & ~S[BASE[i ^ 1]]) for i, x in enumerate(BASE)])
    # Keep only the two mutually exclusive private letters on a B coordinate.
    D = {}
    for i, x in enumerate(BASE):
        E = R[i].item()
        A = [e for e in nonzero(E) if any(S[u] >> e & 1 for u in eligible[x])]
        if i % 2:
            A = [e for e in A if any(S[u] & E == 1 << e for u in eligible[x])]
        D[x] = sum(1 << j for j in A)
        assert len(A) == (2 if i % 2 else 3)
        cap = 1 if i % 2 else 2
        assert max((S[u] & D[x]).bit_count() for u in Q) == cap
        assert sum((S[u] & D[x]).bit_count() == cap for u in eligible[x]) >= 2
    P = {
        x: np.array([(S.get(u, 0) & D[x]).bit_count() for u in range(64)]) for x in BASE
    }
    scores = []
    total = Counter()
    for c, (columns, _, v) in enumerate(past(59, "triangles")[2]["classes"]):
        T = tuple(zip(*columns, strict=True))
        U = unique(T)
        gain = np.zeros(len(W), dtype=int)
        extra = np.zeros_like(gain)
        small = []
        for j, t in enumerate(T):
            q = sum(D[p].bit_count() == 3 for p in t)
            assert v[j] == [27, (8, 8, 6, 5)[q]]
            assert {
                a * 81 + b * 9 + k
                for a, b, k in product(
                    *(tuple(nonzero(int(R[BASE.index(x)]))) for x in t)
                )
            } == set(nonzero(box(t) & U))
            m = P[t[0]][W[:, 0]] * P[t[1]][W[:, 1]] * P[t[2]][W[:, 2]]
            gain += m >= (1 if q < 2 else 2)
            if q <= 1:
                small.append((j, t, q, m))
            if q == 2:
                extra |= (m == 1).astype(int) << j
        score = Counter(zip(gain.tolist(), extra.tolist(), strict=True))
        high = 0
        pairs = 0
        actual = 0
        refined = []
        groups = {s: np.where((gain == s[0]) & (extra == s[1]))[0] for s in score}
        for g, a in score:
            for h, b in score:
                H = g + h + (a & b).bit_count()
                high = max(H, high)
                if H < 8 or (g, a) > (h, b):
                    continue
                V = groups[h, b]
                for i in groups[g, a]:
                    # Two children must share one physical parent in each axis.
                    u = W[i]
                    sizes = np.take([n.bit_count() for n in range(64)], u & W[V])
                    K = np.all(sizes >= 2, axis=1) & np.any(sizes < 3, axis=1)
                    for k in V[K]:
                        if g == h and a == b and i >= k:
                            continue
                        pairs += 1
                        loss = 0
                        for _, t, q, m in small:
                            if not (m[i] and m[k]):
                                continue
                            if any(
                                D[p].bit_count() == 2 and (D[p] & S[a] & S[b]) == 0
                                for p, a, b in zip(t, words[i], words[k], strict=True)
                            ):
                                continue
                            if not q or any(
                                D[p].bit_count() == 3 and D[p] & ~(S[a] | S[b])
                                for p, a, b in zip(t, words[i], words[k], strict=True)
                            ):
                                loss += 1
                        if H - loss < 8:
                            continue
                        actual += 1
                        z = box(words[i]) | box(words[k])
                        cost = sum(local(p, U & box(p) & ~z) for p in T)
                        if cost <= 47:
                            refined.append([words[i], words[k], cost])
        total[len(refined)] += 1
        scores.append([c, int(max(gain)), int(high), pairs, actual, refined])
    return {"signatures": scores, "counts": sorted(total.items())}


if __name__ == "__main__":
    emit(cards)
