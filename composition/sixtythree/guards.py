"""Check punctured symmetric-square frames over a finite field and the short guards."""

from itertools import combinations, pairwise, product
from random import Random

from ._write import emit

LETTERS = "gGhH"
G = (34, 21, 21, 13)
H = (97, -231, 21, -50)
OLD = ["ggggh", "ggghh", "gghgh", "gghGh", "gghhh", "ggHgh", "ggHGh", "ghggh", "ghghh"]


def inverse(m):
    a, b, c, d = m
    return d, -b, -c, a


def mul(x, y):
    a, b, c, d = x
    l, m, r, s = y
    return a * l + b * r, a * m + b * s, c * l + d * r, c * m + d * s


def gram(w):
    mats = dict(zip(LETTERS, [G, inverse(G), H, inverse(H)], strict=True))
    a = 1, 0, 0, 1
    for i in w:
        a = mul(a, mats[i])
    return a


def square(M):
    a, b, c, d = M
    return [
        a * a,
        a * b,
        b * b,
        2 * a * c,
        a * d + b * c,
        2 * b * d,
        c * c,
        c * d,
        d * d,
    ]


def det(M, p):
    a = [[x % p for x in row] for row in M]
    v = 1
    for i in range(len(a)):
        k = next((k for k in range(i, len(a)) if a[k][i]), None)
        if k is None:
            return 0
        if k != i:
            a[i], a[k] = a[k], a[i]
            v = -v
        v = v * a[i][i] % p
        inv = pow(a[i][i], -1, p)
        for j in range(i + 1, len(a)):
            t = a[j][i] * inv % p
            a[j] = [(x - t * y) % p for x, y in zip(a[j], a[i], strict=True)]
    return v


def legal(word):
    return all(a != b.swapcase() for a, b in pairwise(word))


def book():
    cores = ["g" + "".join(w) + "h" for w in product(LETTERS, repeat=3)]
    p = 1009
    cores = [w for w in cores if legal(w)]
    row = {w: square(gram(w)) for w in cores}
    rng = Random(344)
    for _ in range(400):
        take = sorted(rng.sample(cores, 11))
        d = []
        for t in combinations(take, 9):
            u = det([row[w] for w in t], p)
            if not u:
                break
            d.append(u)
        else:
            return take, d
    raise AssertionError


def run():
    take, d = book()
    pairs = {}
    for l, r in product(LETTERS, repeat=2):
        pairs[l + r] = next(
            a + b for a, b in product(LETTERS, repeat=2) if legal(r + a + "gh" + b + l)
        )
    return {"panel": take, "minors_mod1009": d, "guards": pairs}


if __name__ == "__main__":
    emit(run)
