"""One seventh crossing, marginal laws, and explicit second permissions."""

from itertools import combinations, product

from ..sixtyfour import horizons_travel as T
from ._write import emit


def run():
    data = T.P.panels(7, False)
    np = T.np
    home = np.array([data[0, i] for i in range(32)])
    walk = (3, 1, 2, 3, 1, 2, 3)
    G = T.T.laws(walk, home)
    moves = [(1, 10), (4, 10), (0, 8), (5, 10), (7, 8)]

    def test(Q):
        L = [(j, 1 << r) for j, (t, u) in enumerate(Q) for r in range(5) if u >> r & 1]
        assert len(L) == 8
        out = []
        for i, j in combinations(range(8), 2):
            R = list(Q)
            for k in (i, j):
                m, r = L[k]
                t, v = R[m]
                R[m] = (t, v ^ r)
            a = len(set(zip(*(G[h].tolist() for h in R), strict=True)))
            out.append(a)
        return out

    baseline = test(moves)
    assert baseline == [720] * 28
    # Alternative position for each full group with the same observations.
    options = []
    for t, u in moves:
        options.append(
            [
                (j, u)
                for j in range(8)
                if (G[j, u] == G[t, u]).all()
                and all((G[j, k] == G[t, k]).all() for k in range(1, 32) if k & u == k)
            ]
        )
    cases = []
    for seq in product(*options):
        assert test(seq) == baseline
        cases.append(seq)
    split = [(t, 1 << j) for t, u in moves for j in range(4) if u >> j & 1]
    relaxed = test(split)
    print(options, min(relaxed), flush=True)
    return {
        "walk": walk,
        "groups": moves,
        "all": baseline,
        "choices": options,
        "independent": len(cases),
        "split": relaxed,
    }


if __name__ == "__main__":
    emit(run)
