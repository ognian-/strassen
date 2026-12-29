"""Balance the five signed lifts and certify the common multiplier."""

import json
from fractions import Fraction
from itertools import product
from pathlib import Path

from ..fiftyfive.turnboard import bits, board, certificates, mask
from ..fiftysix.ahead import CYCLE, EXTRA

ODD = [
    1,
    2,
    3,
    4,
    5,
    6,
    7,
    8,
    9,
    11,
    22,
    23,
    24,
    25,
    35,
    38,
    39,
    41,
    42,
    43,
    44,
    53,
    55,
    57,
    65,
    67,
    71,
    72,
    73,
    74,
    78,
    90,
]


def examples():
    return json.loads(Path(__file__).with_name("_signedcover.json").read_text())


def original(D):
    C = [tuple(I) for I, _ in D["cover"]]
    extra = []
    for i, j, X in EXTRA:
        t = [*C[i], *C[j]]
        for x in X:
            t.remove(x)
        assert len(t) == len(set(t))
        extra.extend((tuple(sorted(X)), tuple(sorted(t))))
    return set(C + extra)


def saturated(D, G):
    J = D["joint_sites"]
    d = D["dual"]
    local = [mask(i for i, v in enumerate(J) if G[w] >> v & 1) for w in J]

    def visit(t, total, chosen):
        if total == 5:
            yield tuple(bits(chosen))
        while t:
            bit = t & -t
            i = bit.bit_length() - 1
            t ^= bit
            assert total + d[i] <= 5
            yield from visit(t & ~local[i], total + d[i], chosen | bit)

    return set(visit((1 << len(J)) - 1, 0, 0))


def certify(E, M):
    A = E["columns"]
    k = E["scale"]
    K = E["coverage"]
    assert K > 0 and k > 0 and K % k == 0
    assert len({tuple(I) for I, *_ in A}) == len(A)
    assert all(
        tuple(I) in M
        and type(n) is int
        and n > 0
        and len(r) == 5
        and all(type(v) is int and abs(v) <= n for v in r)
        for I, n, *r in A
    )
    for u in range(92):
        rows = [t[1:] for t in A if u in t[0]]
        target = [K, *(k * (u in Q) for Q in CYCLE)]
        assert [sum(col) for col in zip(*rows, strict=True)] == target
    y = E["functional"]
    j = E["target"]
    assert len(y) == 92 and sum(y) > 0
    sums = [sum(y[i] for i in q) for q in M]
    assert min(sums) >= 0
    assert sum(y[i] for i in CYCLE[j]) * k == sum(y) * K
    w = sum(row[1] for row in A)
    assert w * 5 == 189 * K
    R = 0
    z = 0
    largest = 0
    forced = None
    paid = 0
    for (U, a, *x), (V, b, *r) in product(A, repeat=2):
        v = sum(s * r[(2 * i + 3) % 5] for i, s in enumerate(x))
        largest = max(largest, v)
        paid += v
        e = (v + a * b - 1) // (a * b)
        if e > R or (
            e == R
            and v == R * a * b
            and (not forced or v > forced[-1] or forced[-1] < R * forced[2] * forced[3])
        ):
            R = e
            forced = [U, V, a, b, v]
        if v > 0:
            z += 1
    assert paid * 25 == 26 * k**2 and 0 < R <= 5
    assert forced and forced[-1] == R * forced[2] * forced[3]
    cost = R * w * w - paid + k * k
    demand = R * K * K
    save = Fraction(189**2, 25) - Fraction(cost, demand)
    assert save == Fraction(k * k, 25 * R * K * K)
    return {
        "available": len(M),
        "used": len(A),
        "scale": k,
        "envelope": K // k,
        "dual": [j, sum(y), sum(y[i] for i in CYCLE[j]), min(sums), max(sums)],
        "copies": R,
        "limiting": forced,
        "maximum": largest,
        "withdrawals": z,
        "total": paid,
        "cover": w,
        "tariff": [cost, demand],
        "saving": [save.numerator, save.denominator],
        "improvement": str(save * 525 * 20**2 / 4),
    }


def run(times, inputs):
    _, G = board()
    D = certificates()
    C = original(D)
    S = saturated(D, G)
    assert C <= S and (len(C), len(S)) == (77, 1246)
    assert all(len(set(q) & set(ODD)) % 2 == 0 for q in C)
    residues = [len(set(t) & set(ODD)) % 2 for t in CYCLE]
    assert residues == [0, 1, 1, 0, 0]
    p, q = examples()
    small = certify(p, C)
    full = certify(q, S)
    assert (small["envelope"], full["envelope"]) == (16, 4)
    return {"odd": residues, "original": small, "all": full}
