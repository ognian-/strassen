"""Integer support cuts and a different primary tree before validation."""

from math import comb

from ..fiftysix.facetreset import FACES, c, witness
from ..fiftysix.momentfaces import V, det
from ..fiftysix.momentguard import JOINT, ORDER, encode, family, protect, registers
from ..fortyseven.common import past


def cuts():
    Y = witness(208)
    out = []
    for k, J in FACES:
        I = [a for a in range(6) if a != k]
        V1 = [[v[a] for a in I] for v in V[:209]]
        n = [
            (-1) ** i * det([V1[j][:i] + V1[j][i + 1 :] for j in J])
            for i in range(len(I))
        ]
        w = [c.dot(n, v) for v in V1]
        b = sum(abs(x) for x in w[1:])
        h = 3 if k != 3 else 2
        T = [(Y[h], c.dot(n, [Y[a] for a in I]))]
        counts = []
        for i in reversed(range([3, 9, 26, 89][h], 209)):
            d = V[i][h]
            b -= abs(w[i])
            v = comb(i, [3, 9, 26, 89][h] + 1)
            T = [
                (t - r * d, u - r * w[i])
                for t, u in T
                for r in (-1, 0, 1)
                if abs(t - r * d) <= v and abs(u - r * w[i]) <= b
            ]
            counts.append([i, len(T)])
            if not T or len(T) > 5000:
                break
        out.append([k, J, n, counts])
    return out


# Prefix-order trees. Terminal outputs follow from the physical leaves.
def tree(Z):
    if Z is None:
        return (0,)
    j, a, b = Z
    return (j, 1, tree(a), tree(b))


def trial():
    pilots = {
        ORDER: (
            4,
            (
                1,
                (8, (13, None, None), (19, None, None)),
                (7, (5, None, None), (0, None, None)),
            ),
            (3, (1, (3, None, None), (3, None, None)), (0, (0, None, None), None)),
        ),
        JOINT: (
            0,
            (
                22,
                (6, (4, None, None), (1, None, None)),
                (0, (14, None, None), (1, None, None)),
            ),
            (8, (1, (8, None, None), None), (3, (3, None, None), None)),
        ),
    }
    out = []
    old = past(56, "momentguard")
    for seq, L in pilots.items():
        W, priors, books = family(seq)
        A = [encode(v) for v in registers(W).values()]
        rows = []
        for scenario in ("clean", "transient", "persistent"):
            test = protect(A, priors[1], books[1], tree(L), scenario)
            rows.append([scenario, old[seq]["fresh+"][scenario][:3], test[:3]])
        assert rows[0][2][0] == 4 and rows[2][2][0] == 8
        out.append([seq, L, rows])
    return out
