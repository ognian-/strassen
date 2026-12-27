"""Prefix isometries on the two digit trees for the reduced Abel equation."""

import numpy as np


def outputs(p, M, r):
    P = p**M
    a = np.arange(0, P, p, dtype=np.int64)
    A = [a // p**j % p for j in range(M)]
    B = [
        sum((A[i] * A[j - i] for i in range(j + 1)), np.zeros_like(a)) % p
        for j in range(M)
    ]
    F = [
        (
            sum((A[i] * B[j - i] for i in range(j + 1)), np.zeros_like(a))
            + (B[j - 2 * r] if j >= 2 * r else 0)
        )
        % p
        for j in range(M)
    ]
    y = sum(t * p**j for j, t in enumerate(B))
    f = sum(t * p**j for j, t in enumerate(F))
    # Fit the largest cases in int64, reducing before the third product.
    return a, y, f, a * a % P, a * a % P * ((a + p ** (2 * r)) % P) % P


def lead(u, p, M):
    order = np.full(len(u), M, dtype=int)
    digit = np.zeros(len(u), dtype=int)
    for k in range(M - 1, -1, -1):
        col = u // p**k % p
        order[col != 0] = k
        digit[col != 0] = col[col != 0]
    return order, digit


def verify_prefix(u, p, M, permutation=True):
    # Index i denotes word p*i. Equality after removing digits
    # at the input must imply the same output prefix.
    if permutation:
        assert np.array_equal(np.sort(u), np.arange(0, p**M, p))
    for k in range(1, M):
        v = (u % p**k).reshape(-1, p ** (k - 1))
        assert np.array_equal(v, np.broadcast_to(v[0], v.shape))


def match(A, B, X, Y, C):
    # A,B are the first units of the source and target addresses
    # on the regular strata. X and Y are the required values.
    left = np.lexsort((X, A))
    right = np.lexsort((Y, B))
    assert np.array_equal(X[left], Y[right]) and np.array_equal(A[left], B[right])
    result = C.copy()
    result[left] = C[right]
    return result


def compare(p, M, r):
    a, Y, F, Z, G = outputs(p, M, r)
    P = p**M

    def chi(v):
        # Keep the origin, the leading term of every difference,
        # and the critical value 4c^6/27 if it is in range.
        if p == 3 or r == 0 or 6 * r >= M:
            return v
        first = 4 * pow(27, -1, p) % p * p ** (6 * r)
        actual = 4 * p ** (6 * r) * pow(27, -1, P) % P
        return np.where(v % p ** (6 * r + 1) == first, (v - first + actual) % P, v)

    k, d = lead(a, p, M)
    colors = k * p + d
    Y = chi(Y)
    F = chi(F)
    psi = match(colors, colors, Y, Z, a)
    assert np.array_equal(Y, Z[psi // p])
    verify_prefix(psi, p, M)
    src = colors.copy()
    dst = colors.copy()
    use = np.full(len(a), True)
    if p != 3 and 0 < 2 * r < M:
        ix = (k == 2 * r) & (d == (-2 * pow(3, -1, p)) % p)
        for t, v in ((src, -2 * pow(3, -1, p)), (dst, -2 * pow(3, -1, P))):
            b = (a[ix] - v % (p if t is src else P) * p ** (2 * r)) % P
            j, s = lead(b, p, M)
            t[ix] = (M + 1 + j) * p + s
    if p == 3:
        use = k >= 2 * r
    phi = a.copy()
    phi[use] = match(src[use], dst[use], F[use], G[use], a[use])
    assert np.array_equal(F[use], G[phi[use] // p])
    verify_prefix(phi, p, M)
    messages = 1
    shift_count = 0
    if p == 3:
        # The troublesome even leading-one strata in a^3.
        # Store corrections on the image of psi, separately for both signs.
        for l in range(2, min(2 * r, (M + 2) // 3), 2):
            h = 3 * l // 2
            ix = (k == l) & (d == 1)
            n = 3 ** max(0, M - 3 * l - 2)
            messages = max(messages, n)
            slots = a[ix] // 3 ** (l + 1) % n
            vals = F[ix]
            wanted = G[ix]
            for t in (1, 2):
                block = (k == h) & (d == t)
                v = a[block]
                squares = Z[block]
                table = np.zeros(n, dtype=int)
                for j in range(n):
                    first = np.unique(vals[slots == j])
                    second = np.unique(wanted[slots == j])
                    assert len(first) == len(second) == 1
                    delta = (
                        int(v[squares == second[0]][0] - v[squares == first[0]][0]) % P
                    )
                    table[j] = delta
                    assert delta % 3 ** (h + 1) == 0
                    after = (v + delta) % P
                    assert np.array_equal(np.sort(after), v)
                    e = (squares - first[0]) % P
                    g = (after * after - second[0]) % P
                    assert np.array_equal(lead(e, p, M)[0], lead(g, p, M)[0])
                    shift_count += int(bool(delta))
                shift = table[a // 3 ** (l + 1) % n]
                verify_prefix(shift, p, M, False)
                assert l + 1 + max(0, M - 3 * l - 2) <= M - 5 or n == 1
        if r >= 2 and M >= 9:
            left = np.bincount(F, minlength=P)[Y]
            right = np.bincount(G, minlength=P)[Z]
            assert not (left == 3**5).any() and (right == 3**5).any()
            # Representatives attaining the lower bound.
            ix = (a % 27 == 9) & (a < 3 ** (M - 5))
            assert ix.sum() == messages
            assert np.unique(G[ix]).size == messages
    return {
        "prime": p,
        "M": M,
        "contact": r,
        "pairs": len(a) ** 2,
        "messages": messages,
        "nonzero_shifts": shift_count,
        "new_first": int((phi != a).sum()),
        "new_second": int((psi != a).sum()),
    }


def run(times, inputs):
    result = [
        compare(p, M, r)
        for p, M in ((3, 8), (3, 9), (3, 10), (3, 11), (5, 8), (7, 6))
        for r in range((M + 1) // 2 + 1)
    ]
    return {"tests": result, "pairs": sum(row["pairs"] for row in result)}
