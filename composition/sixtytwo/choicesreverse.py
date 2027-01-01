"""Permit one paid inverse of the transition into a fulfilled bill."""

from ..fiftynine.passage import rates
from ..sixtyone.choicesboxes import bits, fork, past
from ._write import emit


def trial(F, word):
    _P, good, _W, A, _maps = F
    start = word[0][1]
    levels = []
    U, V = 1 << start, 0
    prev = start
    for i, x, bill in word[1:]:
        assert A[i][prev] >> x & 1
        assert bill is None or bill >> x & 1
        prev = x
        allowed = good if bill is None else good & bill

        def advance(R, k=i, m=allowed):
            return sum(1 << p for p in bits(m) if A[k][p] & R)

        undo = sum(1 << p for p in bits(U) if A[i][p] & allowed) if bill else 0
        U, V = advance(U), advance(V) | undo
        levels.append([U, V])
    return levels, bool((U | V) >> prev & 1)


def run():
    data = past(61, "choicesboxes")
    F = fork(4)
    B = data["forks"][1]["paths_without_map"]
    full = F[2].index((0, 3, 3))
    pairs = []
    for y, i, _, walk in B["tests"]:
        if not walk:
            continue
        one = [[k, x, m] for k, x, r, m in walk]
        two = one + [[full, one[0][1], None]] + one[1:]
        pairs.append([y, i, one, trial(F, one), trial(F, two)])
    repeats = []
    for n, item in enumerate(data["forks"], 3):
        F = fork(n)
        w = [[None, 0, None]] + [
            [k, x, item["masks"][m] if m is not None else None]
            for k, x, m, z in item["paper"]
        ]
        repeats.append([n, trial(F, w), trial(F, w + w[1:])])
    C = rates()[2]
    base = data["returned"]
    J = base["deletions"]
    prices = []
    for u in base["words"]:
        for v in base["words"]:
            if u[:6] != v[:6] or u[6] == v[6]:
                continue
            assert u[6] in J and v[6] in J
            w = u[:7] + v[5:]
            run = width = 0
            for z in w:
                run = run + 1 if C[z] else 0
                width = max(width, run)
            prices.append([u[5], u[6], v[6], len(w) - 1, sum(C[z] for z in w), width])
    return {"pairs": pairs, "repeats": repeats, "returns": prices}


if __name__ == "__main__":
    emit(run)
