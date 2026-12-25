"""Boolean programs on partial domains. Affine maps are free in the gate count."""

from itertools import combinations


def extend(V, x):
    return V + [u ^ x for u in V]


def vectors(points, n):
    V = [0]
    for i in range(n):
        V = extend(V, sum((x >> i & 1) << j for j, x in enumerate(points)))
    return V


def products(V, F):
    # Keep one representative per coset modulo the available affine span.
    R = {}
    for v in [F] + [V[1 << i] for i in range(len(V).bit_length() - 1)]:
        for x in sorted(R.values(), reverse=True):
            v = min(v, v ^ x)
        if v:
            R[v.bit_length() - 1] = v
    basis = sorted(R.values(), reverse=True)

    def rem(v):
        for x in basis:
            v = min(v, v ^ x)
        return v

    Z = {}
    for i, j in combinations(range(1, len(V)), 2):
        v = V[i] & V[j]
        r = rem(v)
        if r and r not in Z:
            Z[r] = [i, j, v]
    return rem, Z


def solve(V, F, T, budget):
    A = {x ^ (b * F): [i, b] for i, x in enumerate(V) for b in (0, 1)}
    if T in A:
        return [], A[T]
    if budget == 0:
        return
    rem, Z = products(V, F)
    r = rem(T)
    if r in Z:
        i, j, x = Z[r]
        a, b = A[x ^ T]
        return [[i, j]], [a | len(V), b]
    if budget < 2:
        return
    # Augment by the first product. Allows mixed degree and reuse.
    for i, j, x in Z.values():
        u = solve(extend(V, x), F, T, budget - 1)
        if u:
            plan, q = u
            return [[i, j], *plan], q


def evaluate(x, n, plan, q):
    for i, (a, b) in enumerate(plan):
        assert a < 1 << (n + i) and b < 1 << (n + i)
        x |= (((x & a).bit_count() & (x & b).bit_count()) & 1) << (n + i)
    return (q[1] ^ (x & q[0]).bit_count()) & 1


def fold(x, U):
    low = U & -U
    y = x if not x & low else ~x
    return sum(
        int(bool(y & v)) << i
        for i, v in enumerate(1 << j for j in range(9) if U & 1 << j and 1 << j != low)
    )


def minimum(L, R, U, cap):
    values = {fold(x, U): a for a, V in enumerate((L, R)) for x in V}
    n = U.bit_count() - 1
    F = (1 << len(values)) - 1
    T = sum(b << i for i, b in enumerate(values.values()))
    V = vectors(list(values), n)
    for k in range(cap + 1):
        u = solve(V, F, T, k)
        if u:
            g, q = u
            assert len(g) == k and all(
                evaluate(fold(x, U), n, g, q) == a
                for a, V in enumerate((L, R))
                for x in V
            )
            return [k, U, g, q]
