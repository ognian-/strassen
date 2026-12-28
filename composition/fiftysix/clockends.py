"""The zero-height obstruction on row 8 and a common quote for the remote tail on 12."""

from gmpy2 import mpq as Q

from ..fiftyfour._clockopt import EPS
from ..fiftyfour._drift import DEN, jobs

C = (473859, 532468, 532469)
S = 10**8
D20 = Q(".264")


def sign(x):
    return 1 if x >= 0 else -1


def order(U):
    def priority(i):
        x, y, _ = U[i]
        return abs(x), sign(x) * y

    return sorted(range(22), key=priority, reverse=True)


def frame(x):
    return int(x * 10**21)


def cutoff(V):
    x, _y, z = V[114][8]
    a, _b, c = V[114][9]
    return 1 - Q(x * c, a * z) * (1 + EPS)


def near(V):
    rho = cutoff(V)
    assert 0 < rho < 1
    tight = []
    for j, U in enumerate(V):
        O = order(U)
        i, f = O[0], O[4]
        assert abs(U[i][0]) > abs(U[O[1]][0]) and abs(U[O[3]][0]) > abs(U[f][0])
        assert i in (8, 9) and abs(U[12][0]) != abs(U[f][0])

        def slope(k, d, U=U):
            x, y, z = U[k]
            return (
                sign(x) * y
                + (sign(x) * z + d * abs(z) * {20: D20, 8: rho}.get(k, EPS)) / C[0]
            )

        goal = abs(U[f][0]) * (slope(i, -1) - sign(U[i][0]) * U[i][1])
        for k in O[4:]:
            if abs(U[k][0]) < abs(U[f][0]):
                continue
            val = abs(U[i][0]) * (slope(k, 1) - sign(U[f][0]) * U[f][1])
            assert val <= goal
            if val == goal:
                assert i == 9 and k == f == 8
                tight.append(j)
    x, y, z = V[114][8]
    a, b, c = V[114][9]
    assert Q(z, x) < Q(c, a) < 0 and Q(y, x) > Q(b, a)
    return [frame(rho), tight]


def check(U, O, N):
    top, f = O[0], O[4]
    r = [x * S + y for x, y, z in U]
    V = [abs(v) for v in r]
    assert V[top] > max(V[i] for i in O[1:])
    assert min(V[i] for i in O[:4]) > V[f] >= max(V[i] for i in O[5:])
    assert min(sign(U[i][0]) * r[i] for i in O[:5]) > 0
    m = N * DEN
    T = V[top] * m + (sign(r[top]) * U[top][2] * DEN - abs(U[top][2]))
    for i in O[4:]:
        if i == 12:
            continue
        X, _Y, Z = U[i]
        for s in (-1, 1):
            W = s * r[i] * m + (s * Z * DEN + abs(Z) * (26400000000 if i == 20 else 1))
            p = abs(U[f][0]) * T + V[f] * abs(U[top][0]) * m
            q = s * X * V[top] * m + W * abs(U[top][0])
            assert V[f] * T > W * V[top] and p > q
    if 12 in O[:4]:
        return
    assert V[f] > V[12]
    low = []
    hi = []
    for i, (x, y, z) in enumerate(U):
        e = 26400000000 if i == 20 else 1
        low.append(sign(x) * (r[i] + z) * DEN - abs(z) * e)
        hi.append(abs(r[i] + z) * DEN + abs(z) * e)
    assert low[top] > max(hi[i] for i in O[1:] if i != 12)
    # Three other leaders stay above the reference threshold for every q.
    for i in O[1:4]:
        F = abs(U[f][0])
        P = abs(U[top][0])
        assert low[i] * V[top] > V[f] * hi[top]
        assert abs(U[i][0]) * DEN * V[top] + low[i] * P > F * hi[top] + V[f] * P * DEN


def tail(V):
    c = []
    for j, U in enumerate(V):
        O = order(U)
        for N in C:
            check(U, O, N)
        x, _y, z = U[12]
        if 12 not in O[:4]:
            c.append((Q(abs(U[O[4]][0]) - abs(x), abs(z)), j))
    a = min(c)[0]
    points = []
    U = V[122]
    t, _, _, _, f = order(U)[:5]
    r = [x * S + y for x, y, z in U]
    for N in C:
        A = sign(r[t]) * (N * r[t] + U[t][2])
        X = abs(r[f]) * A - sign(r[12]) * (N * r[12] + U[12][2]) * abs(r[t])
        Z = abs(r[t]) * abs(U[12][2])
        assert X > 0
        points.append([N, int(X // Z) + 1, frame(a * N)])
    return {
        "below": len(c),
        "limits": [j for v, j in c if v == a],
        "scale": frame(a),
        "sufficient": points,
    }


def run(times, inputs):
    V = jobs()
    return {"8": near(V), "12": tail(V)}
