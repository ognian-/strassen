"""Pay the public bits in the adviser and the binary degrees on both sides."""

from functools import reduce
from itertools import combinations
from operator import xor

from ..fiftyseven.choicesbase import past
from ..sixtyfour.observations_digits import D, design, init, solve
from ._write import emit


def collisions():
    pairs = list(combinations(D, 2))
    E = [
        sum((z in A and z in B and A[z] != B[z]) << j for j, (A, B) in enumerate(pairs))
        for z in range(1024)
    ]
    full = (1 << 28) - 1

    def tree(mask, value, k):
        group = [j for j in range(1024) if j & mask == value]
        union = 0
        for z in group:
            union |= E[z]
        if union != full:
            return []
        if k == 0:
            return None
        for i in range(10):
            bit = 1 << i
            if mask & bit:
                continue
            u = tree(mask | bit, value, k - 1)
            if u is None:
                continue
            v = tree(mask | bit, value | bit, k - 1)
            if v is not None:
                return [i, u, v]
        return None

    def bad(m):
        A = [0] * 1024
        for z, e in enumerate(E):
            A[z & m] |= e
        return full in A

    return tree(0, 0, 3), [m for m in range(1024) if m.bit_count() <= 4 and not bad(m)]


def proof(pair):
    C, X = design(*pair)
    _, O, P = init(6, X)
    for v, j in P.items():
        if j == 2:
            P[v] = {5: 7, 10: 3}.get(v[0] % 16, j)
    for z, m in O:
        P[z, m] = {1: 3, 3: 2, 14: 3}.get(z % 16, 1)
    P = {v: j - (j > 6) for v, j in P.items()}
    plan = []
    anf = []
    for A in D:
        L = []
        for i in range(16):
            (j,) = {P[z, m] for z, m in A.items() if z % 16 == i}
            L.append(j)
        plan.append("".join(map(str, L)))
        anf.append(
            [reduce(xor, (v for j, v in enumerate(L) if i & j == j)) for i in range(16)]
        )
    return {
        "pair": pair,
        "plan": plan,
        "adviser": anf,
        "decoder": [solve(C, X, P, j) for j in range(7)],
    }


def run():
    old = past(64, "observations_digits")
    totals = [proof(d["pair"]) for d in old["common"]]
    assert all(t["plan"] == totals[0]["plan"] for t in totals)
    return {
        "schedule": totals,
        "projection": collisions(),
        "ladder": old["ladder"],
        "seven": old["seven"],
    }


if __name__ == "__main__":
    emit(run)
