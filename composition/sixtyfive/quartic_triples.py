"""LXV. Prime-two Betti charge of finite triple stocks."""

from itertools import product

from ..sixtyfour.quartic import GAUSSIAN, REAL, matchings, pham_bits
from ._write import emit
from .quartic_stock import add_mod2


def signs(i, j, k):
    if i < j:
        return pham_bits()[i, j, k % 4]
    a, b = pham_bits()[j, i, (-k - 1) % 4]
    return b, a


def triple_mask(active, pivot, phases):
    pos = neg = 0
    plus = minus = 0
    parity = 0
    for n in range(3):
        i, j, k = active[n:] + active[:n]
        # The two inner phases cancel on their common middle bit.
        u, v = signs(i, j, phases[i] - phases[j])
        c, d = signs(i, j, phases[i] - phases[j] - 1)
        assert v == c
        x, y = signs(k, pivot, phases[k])
        a, b = signs(k, pivot, phases[k] + 2)
        x |= a
        y |= b
        high = (u & x) | (d & y)
        low = (u & y) | (d & x)
        parity ^= high | low
        plus |= high & pos
        minus |= low & neg
        pos |= high
        neg |= low
    assert not parity and not (plus & minus)
    return plus, minus


def readings(code):
    i, j, k, a, b = map(int, code)
    active = [i, j, k]
    others = [x for x in range(8) if x not in active]
    for l in others:
        r, h = triple_mask(active, l, {i: 0, j: a, k: b})
        for (p, q), (s, t) in matchings(tuple(x for x in others if x != l)):
            for c, d in product(range(3), repeat=2):
                x, y = signs(p, q, c)
                z, w = signs(s, t, d)
                u = (x & z) | (y & w)
                v = (x & w) | (y & z)
                yield (r | h) & (u | v), (r & v) | (h & u)


def add(rows, basis):
    for x in rows:
        while x:
            k = x.bit_length() - 1
            if k not in basis:
                basis[k] = x
                break
            x ^= basis[k]


def supported(code):
    local = {}
    halves = []
    for x, y in readings(code):
        z = y
        while x:
            k = x.bit_length() - 1
            if k not in local:
                local[k] = (x, y, z)
                break
            a, b, c = local[k]
            z ^= c ^ (y & b) ^ ((x & a) & (y ^ b))
            y ^= b ^ (x & a)
            x ^= a
        else:
            halves.append((y, z))
    basis = {k: (x, y) for k, (x, y, z) in local.items()}
    for x, y in halves:
        while x:
            k = x.bit_length() - 1
            if k not in basis:
                basis[k] = (x, y)
                break
            a, b = basis[k]
            y ^= b ^ (x & a)
            x ^= a
    assert (len(local), len(basis)) == (45, 51)
    return list(basis.values())


def neighbors(stock, step):
    codes = set()
    for name in stock:
        i, j, k, a, b = map(int, name)
        for option in range(3):
            triple = []
            for l, r in [(i, 0), (j, a), (k, b)]:
                if option == 0:
                    l = (l + 1) % 8
                if option == 1 and l < 2:
                    l = 1 - l
                if option == 2 and l == 0:
                    r += step
                triple.append((l, r))
            (x, c), (y, d), (z, e) = sorted(triple)
            codes.add(f"{x}{y}{z}{(d - c) % 4}{(e - c) % 4}")
    return sorted(codes - set(stock))


def field(stock, step):
    total = {}
    halves = []
    for name in stock:
        for x, y in supported(name):
            while x:
                k = x.bit_length() - 1
                if k not in total:
                    total[k] = (x, y)
                    break
                a, b = total[k]
                y ^= b ^ (x & a)
                x ^= a
            else:
                halves.append(y)
    basis = {k: a for k, (a, b) in total.items()}
    large = basis.copy()
    add(halves, large)
    ranks = [len(basis), len(large)]
    more = neighbors(stock, step)
    enlarged = basis.copy()
    for n, name in enumerate(more, 1):
        add([x for x, y in supported(name)], enlarged)
        if len(enlarged) > len(basis):
            break
    extra = None if len(enlarged) == len(basis) else name
    add_mod2(basis, [(0, 1, 0), (1, 2, 0), (2, 3, 0), (3, 4, 0), (0, 4, 3)])
    ranks.append(len(basis))
    add_mod2(basis, [(0, 1, 1)])
    ranks.append(len(basis))
    return {"charges": ranks, "tested": n, "neighbors": len(more), "extra": extra}


def run():
    return {"real": field(REAL, 2), "gaussian": field(GAUSSIAN, 1)}


if __name__ == "__main__":
    emit(run)
