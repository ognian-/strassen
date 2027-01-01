"""One real set of children at every budget, including previously cut short vectors."""

from collections import Counter

from ._write import emit
from .observations_replay import Glucose42, children, cnf, past


def trial(T, B, D, X=None, budget=5200):
    Q = cnf(T, B, X, D)
    with Glucose42(bootstrap_with=Q) as g:
        g.conf_budget(budget)
        a = g.solve_limited()
        witnesses = []
        if a:
            live = {abs(v) for c in Q for v in c if abs(v) <= 576} & set(g.get_model())
            Z = 0
            for j, p in enumerate(T):
                row = [r for r in range(64) if 64 * j + 1 + r in live]
                assert 1 <= len(row) <= B[j]
                for r in row:
                    Z |= children(p)[r]
                witnesses.append(row)
            assert Z == (1 << 729) - 1 and sum(map(len, witnesses)) <= 49
        return [a, len(Q), witnesses]


def tasks():
    medium = past(61, "observations_triangles")["regular"]
    stock = past(59, "nine")["other"]
    targets = {
        j: [index for index, h, _ in decisions if h is None]
        for k, j, *_, decisions in past(63, "observations_routes")["records"]
        if k == 48
    }
    for j, (label, words, D, extra) in enumerate(stock):
        T = tuple(map(tuple, words))
        if j in targets:
            for i in targets[j]:
                B = D.copy()
                B[i] += 1
                yield j, T, D, B
        if sum(D) == 47 and medium[j][3][3] == 1:
            yield j, T, D, medium[j][3][4]


def run():
    R = []
    H = Counter()
    for j, T, D, B in tasks():
        assert sum(B) == 49
        S = trial(T, B, D)
        R.append([j, sum(D), B, *S])
        H[sum(D), S[0]] += 1
    return {"summary": [[k, a, v] for (k, a), v in H.items()], "records": R}


if __name__ == "__main__":
    emit(run)
