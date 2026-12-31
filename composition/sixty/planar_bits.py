"""One exact integer addition circuit for many outputs near a rank-one table."""

from gmpy2 import mpz, sign


def blocks(size, times):
    """Build all subset sums once per group. Use one addition per non-singleton."""

    def bill(g):
        q, r = divmod(size, g)
        make = q * (2**g - g - 1) + (2**r - r - 1)
        return make + times * (q + bool(r))

    return min((bill(g), g) for g in range(1, min(size, 24) + 1))


def schedule(n, rho, h, weak, strong, peak):
    """Peak and denominator are for the scaled integral output."""
    m = n + 1
    L = peak.bit_length()
    D = L + (2 * h * rho * (weak + strong) + weak - 1) // weak
    W = int(D).bit_length() + 1
    # L+1 signed or unsigned subset reads per input group for shared partial sums.
    # W two's complement bits per correction. L Horner and W-1 output doublings.
    bx, g = blocks(m, L + 1 + n * W)
    by, q = blocks(L, n)
    base, t = blocks(m, n * (L + 1))
    return {
        "magnitude": L,
        "correction": W,
        "limit": int(D),
        "bits": (L + 1) * (m + n) + W * m * n,
        "dense_bits": (L + 1) * m * n,
        "groups": [g, q, t],
        "additions": bx + by + L + n * W,
        "dense_additions": base + n * L,
    }


def table(row, K, rule):
    """Compile the largest-relation-column expansion, with no division on inputs."""
    L = rule["magnitude"]
    k = max(range(len(K)), key=lambda a: abs(K[a]))
    C = [r[k] for r in row]
    assert max(map(abs, C)) < 2**L
    partial = [[(v << t) // K[k] for v in K] for t in range(L)]
    start = [v // (2 * K[k]) for v in K]
    masks = []
    prev = start
    for part in partial:
        E = [a - 2 * b for a, b in zip(part, prev, strict=True)]
        assert set(E) <= {0, 1}
        masks.append(E)
        prev = part
    residual = []
    for c, word in zip(C, row, strict=True):
        other = word.copy()
        for h, bits in enumerate(partial):
            if (abs(c) >> h) & 1:
                other = [v - sign(c) * b for v, b in zip(other, bits, strict=True)]
        assert max(map(abs, other)) <= rule["limit"]
        residual.append(other)
    return C, start, masks, residual


def test_circuit(B, i, rows, K, rule):
    """Check all columns of the compiled circuit with the actual physical basis."""
    n = B.n
    C, start, masks, residual = table(rows, K, rule)
    U = B.U[B.physical]
    assert start[i] == 0 and all(r[i] == 0 for r in masks + residual)
    peak = max(max(map(abs, v)) for v in residual)

    def returned(bits):
        z = [mpz(0)] * n
        for a, b in enumerate(bits):
            if b:
                for j in U[a].nonzero()[0].tolist():
                    z[j] += b * int(U[a, j])
        return z

    prev = returned(start)
    partial = []
    for mask in masks:
        prev = [2 * x + y for x, y in zip(prev, returned(mask), strict=True)]
        partial.append(prev)
    for j, c in enumerate(C):
        z = returned(residual[j])
        for h, bits in enumerate(partial):
            if (abs(c) >> h) & 1:
                z = [x + sign(c) * y for x, y in zip(z, bits, strict=True)]
        assert z == [B.index[i] * (a == j) for a in range(n)]
    return {"returned": n, "largest_correction": int(peak)}


def prices(B, data, new, detail):
    G = [abs(v) for v in B.G if v]
    weak, strong = min(G), max(G)
    assert B.G.count(0) == 1 and B.G[-1] == 0

    def plan(peak, rho):
        return schedule(B.n, rho, B.h, weak, strong, peak)

    bills = {}
    for x in data["prices"]:
        bill = plan(x[1], 1)
        k = bill["magnitude"]
        if k not in bills:
            bills[k] = [bill, 0]
        bills[k][1] += 1
    best, rows, K = detail
    previous = next(x for x in data["prices"] if x[0] == best["slot"])
    assert previous[1:4] == best["population"]
    assert previous[11:] == best["physical"]
    out = {"all": [v for k, v in sorted(bills.items())], "restored": []}
    for receipt, rows, K in (detail, new):
        rule = plan(receipt["population"][0], receipt["denominator"])
        t = {"result": receipt, "schedule": rule}
        if B.p == 6:
            t.update(test_circuit(B, receipt["slot"], rows, K, rule))
        out["restored"].append(t)
    return out
