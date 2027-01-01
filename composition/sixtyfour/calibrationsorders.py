"""LXIV. Ordered first variations, erasing a register, and integral marked heights."""

from functools import cache
from itertools import combinations, product
from math import gcd, prod

from ..sixtythree.calibrationsdihedral import H, R, S, plus, variants
from ._write import emit

colors = [(0, -1), (2, -1), (0, 1)]
letters = "ABC"
cells = list(product(range(5), repeat=2))


def matrices():
    out = {}
    for m in (1, 2):
        orders = [
            tuple((k + a * m * i) % 5 for i in range(5))
            for k, a in product(range(5), (1, -1))
        ]
        for X, Y in product(variants(R, orders), variants(S, orders)):
            W = ""
            for i, j in cells:
                a = b = c = d = 0
                for l, (u, z) in enumerate(X[i]):
                    for r, (v, w) in enumerate(Y[j]):
                        f = H(u, v) * (3 - 2 * m) ** (l + r)
                        x, y = plus(z, w)
                        a += f * x
                        b += f * y
                        if l == 0:
                            c += f * x
                            d += f * y
                assert (a, b) == (5, 0)
                W += letters[colors.index((c // 5, d // 5))]
            out[m, W] = out.get((m, W), 0) + 1
    assert len(out) == 20 and set(out.values()) == {10}
    return sorted(out)


def erase(L):
    if L == 0:
        return [0]
    if L == 1:
        return [1 << i for i in range(25)]
    return [
        sum(1 << j for j, c in enumerate(cells) if c[a] == i)
        for a, i in product(range(2), range(5))
    ]


def fixed(D, whole, L):
    masks = set()
    for (m, x), (k, y) in combinations(D, 2):
        if whole or m != k:
            d = sum(1 << i for i in range(25) if x[i] != y[i])
            masks.update(d & ~e for e in erase(L))
    masks = sorted(d for d in masks if d % 2 == 0)
    cols = [sum(1 << j for j, x in enumerate(masks) if x >> i & 1) for i in range(25)]

    def f(i, k, h):
        if not h:
            return []
        if not k:
            return None
        for j in range(i, 26 - k):
            a = f(j + 1, k - 1, h & ~cols[j])
            if a is not None:
                return [j, *a]

    for k in range(5):
        row = f(1, k, (1 << len(masks)) - 1)
        if row is not None:
            return [0, *row]
    raise AssertionError


def adaptive(D, whole, L):
    P = erase(L)
    width = len(P)
    obs = [[0] * 4 for _ in range(25)]
    group = [((1 << width) - 1) << (k * width) for k in range(len(D))]
    if not whole:
        group = [sum(group[:10]), sum(group[10:])]
    for k, (_, word) in enumerate(D):
        for j, p in enumerate(P):
            for i, x in enumerate(word):
                obs[i][3 if p >> i & 1 else letters.index(x)] |= 1 << (k * width + j)
    root = sum(group)

    @cache
    def tree(mask, d):
        groups = [i for i, m in enumerate(group) if m & mask]
        if len(groups) <= 1:
            return groups
        if not d or len(groups) > 3**d and not L:
            return None
        for i in range(1 if mask == root else 25):
            ts = [mask & a for a in obs[i]]
            if mask in ts:
                continue
            children = []
            for t in ts:
                b = tree(t, d - 1)
                if b is None:
                    break
                children.append(b)
            else:
                return [i, *children]

    for d in (3 + int(L != 0), 4 + int(L != 0)):
        a = tree(root, d)
        if a is not None:
            tree.cache_clear()
            return [d, a]
    raise AssertionError


U = (1, 0)
V = (0, 1)
E = (1, 1)
F = (1, -1)
T = [(U,) * 4, (V,) * 4, (E,) * 4, (F,) * 4, (U, V, E, (0, 0))]
BITS = list(product(range(2), repeat=4))


def row(X):
    return [prod(x[i] for x, i in zip(X, t, strict=True)) for t in BITS]


def add(X):
    return list(map(sum, zip(*map(row, X), strict=True)))


def bit(X):
    return sum((c % 2) << i for i, c in enumerate(X))


def binary(goal):
    one = {bit(row(v)): v for v in product((U, V, E), repeat=4)}
    two = {x ^ y: (u, v) for x, u in one.items() for y, v in one.items()}
    for d in (32489, 32489 ^ 38782):
        assert all((d ^ 1 ^ x) not in two for x in two)
    for x, u in one.items():
        for y, v in two.items():
            if (z := goal ^ x ^ y) in two:
                return [u, *v, *two[z]]
    raise AssertionError


def equations():
    X = [list(map(list, z)) for z in T]
    X[1][0] = [0, -1]
    X[2][0] = [-41, -41]
    X[3][0] = [41, -41]
    X[0][0] = [1, 0]
    goal = [
        (1, 0, 1, 1, 2)[sum(t)] - (0, 1, 1, 2, 3)[sum(t)] + 9 * (not any(t))
        for t in BITS
    ]
    assert all((a - b) % 9 == 0 for a, b in zip(add(X), goal, strict=True))
    for k in (9, 27):
        A = []
        for i, x in enumerate(X):
            for j in range(4):
                for f in (U, V):
                    q = list(x)
                    q[j] = f
                    A.append(row(q))
        r = [
            [(a % 3) for a in t] + [((b - c) // k) % 3]
            for t, b, c in zip(zip(*A, strict=True), goal, add(X), strict=True)
        ]
        piv = []
        for j in range(40):
            if len(piv) == 16:
                break
            y = next((v for v in r[len(piv) :] if v[j]), None)
            if y is None:
                continue
            i = len(piv)
            l = r.index(y, i)
            r[l], r[i] = r[i], r[l]
            r[i] = [(a * y[j]) % 3 for a in y]
            for t in range(16):
                if i != t:
                    r[t] = [
                        (a - r[t][j] * b) % 3 for a, b in zip(r[t], r[i], strict=True)
                    ]
            piv.append(j)
        assert len(piv) == 16
        for j, q in zip(piv, r, strict=True):
            X[j // 8][(j % 8) // 2][j % 2] += q[-1] * k
    B = binary(bit(goal))
    Y = [
        [
            [
                ((a + 81 * (a - b)) % 162 + 81) % 162 - 81
                for a, b in zip(c, d, strict=True)
            ]
            for c, d in zip(x, y, strict=True)
        ]
        for x, y in zip(X, B, strict=True)
    ]
    residual = [a - b for a, b in zip(add(Y), goal, strict=True)]
    assert all(a % 162 == 0 for a in residual)
    J = [x // 9 + int(i == 0) for i, x in enumerate(residual)]
    proj = [a - J[1] * (0, 1, 1, 2, 3)[sum(t)] for a, t in zip(J, BITS, strict=True)]
    assert gcd(*proj) == 1
    return {"binary": B, "factors": Y, "C": J}


def run():
    D = matrices()
    bills = []
    for whole, L in product(range(2), range(3)):
        K = fixed(D, whole, L)
        A = adaptive(D, whole, L)
        bills.append([whole, L, K, *A])
        print(whole, L, K, A[0], flush=True)
    return {"matrices": D, "bills": bills, "example": equations()}


if __name__ == "__main__":
    emit(run)
