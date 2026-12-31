"""Peak and rowwise sum for an entire integral inverse after deletion."""

from gmpy2 import gcdext, mpz, sign


def centered(t, b):
    v = t % b
    return v if 2 * v <= b else v - b


def signed_sum(v, S):
    return sum(t if s > 0 else -t for t, s in zip(v, S, strict=True) if s)


def relation(B, i):
    G, H, C, d, z = B.G, B.H, B.C, B.d, B.z
    K = [(G[i] * s - H[i] * r) // d for r, s in zip(G, H, strict=True)]
    a, u, v = gcdext(G[i], H[i])
    b, x, y = gcdext(a, C[i])
    assert b == 1 and K[i] == 0
    use_h = abs(H[i]) > abs(G[i])
    P = H if use_h else G
    c = -x * u * d + y * H[z] if use_h else x * v * d + y * G[z]
    c = centered(c, abs(P[i]))
    V = [(p + c * k) // P[i] for p, k in zip(P, K, strict=True)]
    assert V[i] == 1
    return K, P, V, c, use_h


def profile(B, i):
    n = B.n
    K, P, V, c, h = relation(B, i)
    beta = P[i]
    b = abs(beta)
    y = [B.entry(j, i) for j in range(n)]
    R = [centered((r if h else 0) - c * a, b) for r, a in zip(B.r, y, strict=True)]
    m = [
        (s + c * a - (r if h else 0)) // beta for s, r, a in zip(R, B.r, y, strict=True)
    ]
    km = max(map(abs, K))
    rm = max(map(abs, R))
    E = B.h * (b + max(map(abs, P)))
    # Uniformly unique nearest representative and hence unique l1 choice.
    assert (b - 2 * rm) * km > 2 * E
    slots = [a for a, t in enumerate(K) if (km - abs(t)) * rm <= 2 * E]
    clients = [j for j, t in enumerate(R) if (rm - abs(t)) * km <= 2 * E]

    def value(j, a):
        return B.entry(j, a) - y[j] * V[a] + m[j] * K[a]

    top = max((abs(value(j, a)), -j, -a) for a in slots for j in clients)
    peak, j0, k0 = int(top[0]), -top[1], -top[2]
    assert abs(b * peak - km * rm) <= E

    # Signed projections of Y are recovered to within one half from
    # row sums of Q/Z. The signs need no individual entry inspection.
    S = list(map(sign, K))
    small = min(abs(k) for k in K if k)
    zero = [a for a, t in enumerate(K) if a != i and not t]
    T = B.Q @ S[:n]
    v = signed_sum(V, S)
    g = signed_sum(B.G, S)
    k = sum(map(abs, K))
    total = mpz(0)
    count = 0
    exceptions = 0
    charges = []
    for j in range(n):
        if abs(R[j]) * small > E:
            right = ((int(T[j]) + B.Z // 2) * B.d - B.Z * B.r[j] * g) // B.D
            main = (right - y[j] * v + m[j] * k) * sign(beta * R[j])
            assert main > 0
            extra = [abs(value(j, a)) for a in zero]
            cost = main + sum(extra)
            weight = n + 1 - extra.count(0)
        else:
            exceptions += 1
            q = [abs(value(j, a)) for a in range(n + 2)]
            cost = sum(q)
            weight = len(q) - q.count(0)
        count += weight
        total += cost
        if j in (j0, B.before["target"]):
            q = [abs(value(j, a)) for a in range(n + 2)]
            assert sum(q) == cost and weight == len(q) - q.count(0)
            assert max(q) <= peak and (j != j0 or max(q) == peak)
            charges.append([j, int(max(q)), int(cost)])
    prior = next((v for v in B.before["charged"] if v[0] == i), None)
    if prior:
        assert prior[2] == 1
        assert (
            next(row[1:] for row in charges if row[0] == B.before["target"])
            == prior[8:10]
        )
        if B.p == 6:
            assert [peak, int(total)] == prior[10:12]
    return [
        i,
        peak,
        int(total),
        count,
        j0,
        k0,
        len(slots),
        len(clients),
        len(zero),
        exceptions,
        charges,
    ]
