"""One physical width, two rational transports and a cyclic reduction."""

from fractions import Fraction as Q
from itertools import permutations
from math import ceil, gcd

from ..sixtyfour.angles import sign
from ._write import emit


def atan(z, n):
    t = sum((-1) ** i * z ** (2 * i + 1) / (2 * i + 1) for i in range(n))
    return sorted((t, t + (-1) ** n * z ** (2 * n + 1) / (2 * n + 1)))


def pi():
    a, b = atan(Q(1, 5), 18)
    c, d = atan(Q(1, 239), 6)
    return 16 * a - 4 * d, 16 * b - 4 * c


def transport(n, s):
    if s == 0:
        return [0, 0]
    # Rational half angle, either side of the uniform step.
    L, H = pi()
    N = 64 * n * n
    a, b = round(L * N / (2 * n)) + s, round(H * N / (2 * n)) + s
    assert a == b
    l, h = atan(Q(a, N), 5)
    assert 2 * l > H / n if s > 0 else 2 * h < L / n
    assert max(H / n - 2 * l, 2 * h - L / n) < Q(1, 8 * n * n)
    return [N, a]


def orbit(bounds, n):
    # endpoints inclusive, stations indexed 0 through n-1. Retain all n
    # windows even if some can be shortened. Starts are 1,...,n.
    t = 0
    visited = {}
    while t % n not in visited:
        visited[t % n] = (t, len(visited))
        t = t // n * n + bounds[t % n]
    first, j = visited[t % n]
    p = len(visited) - j
    b = (t - first) // n
    assert gcd(p, b) == 1 and b >= 1
    return p, b


def assay(n, k):
    result = []
    _, hi = pi()
    assert (2 * k + 1) * hi / (2 * n) < Q(1, 40)
    for s in (-1, 0, 1):
        N, A = transport(n, s)
        rows = []
        for t in (2 * k - 1, 2 * k, 2 * k + 1):
            # For integer width ties use the proved sign of the generator.
            bounds = []
            for i in range(n):
                e = (
                    k - 1
                    if t < 2 * k or (t == 2 * k and (not s or (s > 0) == (i + k < n)))
                    else k
                )
                bounds.append(i + e)
            assert all(y >= x for x, y in zip(bounds, [*bounds[1:], n + bounds[0]]))
            p, b = orbit(bounds, n)
            T = Q(p, b)
            if t != 2 * k:
                expected = Q(n, t // 2)
            elif not s:
                expected = Q(n, k - 1)
            elif s > 0:
                expected = Q(n - 1, k - 1)
            elif gcd(n + 1, k) > 1:
                expected = Q(n + 1, k)
            else:
                h = (-pow(n + 1, -1, k)) % k
                expected = Q(h * (n + 1) + 1, h * k)
            assert T == expected
            common = 0 if T <= 300 else 300 * ceil(1 / (T - 300)) + 1
            rows.append([t, p, b, common])
        result.append([s, N, A, rows])
    return [n, k, result]


def seven():
    def search(x, n, k):
        def attack(y):
            return tuple(
                sum(1 << j for j, t in enumerate(y) if (t - i) % n < k)
                for i in range(n)
            )

        A = attack(x)
        rights = []
        for y in sorted(set(permutations(x))):
            if n == 7 and y[0] != 0:
                continue
            B = attack(y)
            if max((a | b).bit_count() for a in A for b in B) <= 5:
                rights.append((y, B))
        valid = None
        for y, B in rights:
            T = {a | b for a in A for b in B}
            for z, C in rights:
                if all(t | c < 127 for c in C for t in T):
                    valid = x, y, z
                    break
            if valid:
                break
        return [len(rights), valid]

    tight = search(tuple(range(7)), 7, 3)
    slack = search((0, 1, 2, 2, 3, 4, 4), 5, 2)
    assert tight == [4, None] and slack[1]
    return tight, slack


def run():
    # Physical width upper guard uses the earlier -1/40 margin.
    from ..fiftyseven.movement import read

    panels = read("seams", 64)
    assert sum(not v["join_acute"] for v in panels["37"]) == 1
    from ..sixtyfour.angles import product

    C = panels["37"][0]["right"]
    a, b, c, d = product(C, (C[0], C[1], -C[2], -C[3]))
    assert sign(c, d) > 0 and sign(40 * a + 592**2, 40 * b) < 0
    D = [
        assay(n, k)
        for k, n in [
            (2, 598),
            (2, 601),
            (4, 1200),
            (4, 1201),
            (4, 1202),
            (4, 1203),
            (2, 500),
            (2, 700),
        ]
    ]
    print(D, flush=True)
    return {"frames": D, "circle": C, "seven": seven()}


if __name__ == "__main__":
    emit(run)
