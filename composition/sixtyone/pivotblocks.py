"""Recover the cyclic actions and the actual marginal constraints."""

from itertools import product

from ..fortyseven.common import past
from ..sixty.batchreturn import F, gaussian, walsh
from ..sixty.choicesbase import emit


def sample(k):
    src = past(59, "pentagon")
    X, Y = [
        [[F(*v) for v in row] for row in mat] for mat in src["maps"][2 * k : 2 * k + 2]
    ]
    M = []
    for i, j in product(range(7), repeat=2):
        v = walsh([x * y for x, y in zip(X[i], Y[j], strict=True)])
        if any(v):
            M.append([*v, F(int(i == j))])
        else:
            assert i != j
    V = src[("s", "r")[k]]
    E = [V[i] ^ V[(i + 1) % 5] for i in range(5)]
    D = [V[(i + 2) % 5] ^ V[(i + 4) % 5] for i in range(5)]
    if k:
        E, D = D, E
    rotate = list(range(17))
    for group in [V, E, D]:
        for i, j in zip(group, group[1:] + group[:1], strict=True):
            rotate[i] = j

    def rk(rows):
        return len(gaussian(rows)[0])

    diff = [[r[t] for t in rotate] for r in M]
    ranks = [rk(M), rk(M + diff)]
    for J in [V, E + D + [0], range(16)]:
        rows = [[r[j] for j in J] for r in M]
        ranks.extend([rk(rows), rk(rows + [[v.conjugate() for v in r] for r in rows])])
    assert ranks[:2] == [8, 8] and ranks[-2:] == [8, 15]
    assert ranks[4] == 6
    p = F(1, -1) if k else F(0, 1)
    gamma = [v for v in M[0][:16]]
    signal = [5 * gamma[j] - sum(gamma[h] for h in V) for j in V]
    assert any(signal) and not sum(signal)
    for v in M:
        assert not sum(v[:16])
        assert not p * sum(v[j] for j in E) + sum(v[j] for j in D) + (F(3) - p) * v[0]
        assert all(
            not (v[j] - v[D[0]] + (F(1) - p) * (v[i] - v[E[0]]))
            for i, j in zip(E, D, strict=True)
        )
    return {
        "p": p.key(),
        "signal": [v.key() for v in signal],
        "permutation": rotate,
        "ranks": ranks,
        "basis": [[u.key() for u in r] for r in M],
    }


def run():
    return [sample(k) for k in range(2)]


if __name__ == "__main__":
    emit(run)
