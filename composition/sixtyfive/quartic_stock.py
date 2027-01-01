"""LXV. Robustness on the actual Betti lattice and independent radical letters."""

from collections import Counter
from itertools import product
from math import gcd

from ..sixtyfour.quartic import FIXED, extend, pham_planes, two_ranks
from ..sixtyfour.quartic_loss import ALL
from ..sixtytwo.quartic import triples
from ._write import emit

STOCK = [*FIXED, (1, 4, 1), (1, 5, 2), (4, 5, 2)]


def norm(pair):
    x, y = pair
    return x * x + y * y


def euclid(basis, menu):
    units = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    for i, j, t in menu:
        for a, b, c in triples(i, j):
            r = {a: units[0], b: units[(t + 1) % 4], c: units[(2 * t + 1) % 4]}
            while r:
                h = min(r)
                if h not in basis:
                    basis[h] = r
                    break
                p = basis[h]
                a, b = r[h]
                c, d = p[h]
                q = c * c + d * d
                m = (a * c + b * d + q // 2) // q
                n = (b * c - a * d + q // 2) // q
                for k, (x, y) in p.items():
                    u, v = r.get(k, (0, 0))
                    z = (u - m * x + n * y, v - m * y - n * x)
                    if z == (0, 0):
                        r.pop(k, None)
                    else:
                        r[k] = z
                if h in r:
                    assert norm(r[h]) < q
                    basis[h], r = r, p.copy()


def add_mod2(basis, menu):
    for e in menu:
        for x, _ in pham_planes(e):
            while x:
                k = x.bit_length() - 1
                if k not in basis:
                    basis[k] = x
                    break
                x ^= basis[k]


def repair_functionals(basis):
    # Two linear forms on the entire 1107-dimensional space reduced modulo two.
    enlarged = basis.copy()
    add_mod2(enlarged, [STOCK[9]])
    assert len(enlarged) == 1107
    for j in sorted(enlarged.keys() - basis.keys()):
        y = 0
        for k, x in sorted(enlarged.items()):
            if (k == j) ^ ((x & y).bit_count() % 2):
                y |= 1 << k
        yield y


def table(basis):
    a, b = repair_functionals(basis)
    result = []
    for edge in ALL:
        hit = set()
        for x, _ in pham_planes(edge):
            w = ((a & x).bit_count() % 2) * 2 + (b & x).bit_count() % 2
            if w:
                hit.add(w)
            if len(hit) == 2:
                break
        result.append([edge, len(hit)])
    return result


def drops(idx, mod2, gauss):
    if len(idx) > 1:
        mid = len(idx) // 2
        for keep, omit in [(idx[:mid], idx[mid:]), (idx[mid:], idx[:mid])]:
            A = mod2.copy()
            B = gauss.copy()
            rows = [STOCK[k] for k in keep]
            add_mod2(A, rows)
            euclid(B, rows)
            yield from drops(omit, A, B)
        return
    assert len(gauss) == 1107
    norms = [norm(v[k]) for k, v in gauss.items()]
    assert all(x > 0 and x & (x - 1) == 0 for x in norms)
    yield idx[0], len(mod2), sum(x.bit_length() - 1 for x in norms)


def letter(name, x):
    p, u, e, d = x
    if name in "aA":
        return p + (-1 if name == "A" else 1) * u, u, e, d
    if name == "D":
        return p - u, u, e, d + u
    if name in "Zz":
        return p, u + (2 if name == "Z" else -2) * p, e, d
    assert name == "X"
    return 3 * p - 2 * u, 2 * p - u, e - p + u, d


def act(word, x):
    for s in reversed(word):
        x = letter(s, x)
    return x


def translate(word):
    rows = []
    for j in range(4):
        v = tuple(int(i == j) for i in range(4))
        w = act(word, v)
        assert v[:2] == w[:2]
        if j > 1:
            assert w == v
        else:
            rows.append(w[2:])
    return [list(x) for x in zip(*rows, strict=True)]


def radical():
    translations = [translate(w) for w in ["XazA", "Da", "aXazAA", "zDaZ"]]
    assert translations == [
        [[-1, 1], [0, 0]],
        [[0, 0], [0, 1]],
        [[-1, 2], [0, 0]],
        [[0, 0], [2, 1]],
    ]
    returns = []
    for x in [(1, 0), (0, 1), (2, 2)]:
        labels = [act(w, x + (0, 0))[2:] for w in ["", "Da", "XazA", "XazADa"]]
        prices = []
        for r in [3, 4]:
            seen = {
                tuple(a - b for y in w[:-1] for a, b in zip(y, w[-1], strict=True))
                for w in product(labels, repeat=r)
            }
            prices.append(len(seen))
        p, q = x
        returns.append([x, gcd(p, q) * gcd(2 * p, q), labels, prices])
    return [translations, returns]


def run():
    x = sorted(drops(list(range(13)), {}, {}))
    basis = {}
    h = []
    extend(basis, h, STOCK[:9] + STOCK[10:])
    assert two_ranks(basis, h) == (1105, 1107)
    assert [i for i, n, _ in x if n < 1107] == [9]
    repairs = table({i: u for i, (u, _) in basis.items()})
    return {
        "drops": x,
        "repairs": repairs,
        "counts": sorted(Counter(y for _, y in repairs).items()),
        "motion": radical(),
    }


if __name__ == "__main__":
    emit(run)
