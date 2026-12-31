"""LX. Cost of dividing actual turn products before the signs are announced."""

from collections import Counter
from math import gcd, lcm

from ..fiftyeight.exterior import mixed
from ..fiftynine._installed import Modular, N, O, base, combine, multiply, price, twice
from ..fiftynine._signs import FULL, W, edge, profiles
from ..lix_pilot.tetrahedral import denominator, readouts
from .walkcells import save


def rank(data):
    basis = {}
    for row in data:
        x = sum((v % 2) << i for i, v in enumerate(row))
        while x:
            t = x & -x
            if t not in basis:
                basis[t] = x
                break
            x ^= basis[t]
    return len(basis)


def type4(rows):
    # Independent row and column elimination in Z/4.
    basis = {}
    doubles = []
    for row in rows:
        a = [x % 4 for x in row]
        for j, r in basis.items():
            a = [(x - a[j] * y) % 4 for x, y in zip(a, r, strict=True)]
        if any(x % 2 for x in a):
            k = next(j for j, x in enumerate(a) if x % 2)
            basis[k] = [x * a[k] % 4 for x in a]
        else:
            doubles.append([x // 2 for x in a])
    return len(basis), rank(
        doubles + [[x % 2 for x in r] for r in basis.values()]
    ) - len(basis)


def incidence(selection):
    # A times independent formal inner coordinates, before B is applied.
    A = (
        (1, 0, 0, 1, -1, 0, 1),
        (0, 0, 1, 0, 1, 0, 0),
        (0, 1, 0, 1, 0, 0, 0),
        (1, -1, 1, 0, 0, 1, 0),
    )
    B = ((-1, 0, 0, 1), (0, 0, -1, 0), (0, -1, 0, 0), (-1, 1, -1, -1))
    T = twice()
    assert all(v % 2 == 0 for row in T for v in row[:49])
    assert [row[49:] for row in T] == [
        [a[j // 4] * b[j % 4] for j in range(28)] for a in A for b in B
    ]
    rows = [
        [a[j // 4] * int(j % 4 == b) for j in selection] for a in A for b in range(4)
    ]
    r = rank([[x[j + 49] for j in selection] for x in T])
    h = rank(rows)
    return r, h


def trial(name, sel, signs):
    slots = [p for j, p in enumerate(base) if j - 49 not in sel]
    if signs:
        for i, s in enumerate(signs):
            u, v = sel[i], sel[(i + 1) % len(sel)]
            for t in (1, -1):
                slots.append(multiply(*combine(N[v], N[u], s * t, -2 * t)))
    else:
        for j in sel:
            ref = O[(j + 1) * 7 + 6]
            for t in (1, -1):
                slots.append(mixed(N[j], ref, t))
    assert denominator(readouts(slots, False)) == 1
    R = readouts(slots, True)
    D = denominator(R)
    odd = D
    while odd % 2 == 0:
        odd //= 2
    slot_prices = [
        lcm(*(row[j].denominator for row in R if j in row)) for j in range(len(slots))
    ]
    rows = [[int(4 * odd * row.get(j, 0)) for j in range(len(slots))] for row in R]
    counts = Counter(slot_prices)
    r, h = incidence(sel)
    four, two = type4(rows)
    assert (four, two) == (r, 12 + h - 2 * r)
    if sel:
        n = len(sel)
        assert slot_prices[-2 * n :] == [D] * (2 * n)
    if signs:
        assert all(t in (1, 2) for t in slot_prices[: -2 * n])
        # Odd part of the complete row module is the cyclic signed direction.
        marks = [1]
        for s in signs[:-1]:
            marks.append(s * marks[-1])
        for row in rows:
            assert all(x % odd == 0 for x in row[: -2 * n])
            for i, t in enumerate(marks):
                a, b = row[-2 * n + 2 * i : -2 * n + 2 * i + 2 or None]
                assert a == b
                assert (a * pow(2, i + 1) * t * signs[i] - row[-1]) % odd == 0
        assert gcd(odd, *(row[-1] for row in rows)) == 1
    return {
        "name": name,
        "sel": sel,
        "signs": signs,
        "prices": price(D),
        "individual": sorted(counts.items()),
        "base4": four,
        "base2": two,
        "h": h,
        "odd": odd,
        "full_index": 4**four * 2**two * odd,
    }


def run():
    # Held order independent of the signs.
    bank = Modular()
    assert bank.include(base) == 77
    assert (
        bank.include(
            [
                multiply(N[v][0], N[u][1])
                for i in range(len(W))
                for u, v in ((W[i - 1], W[i]), (W[i], W[i - 1]))
            ]
        )
        == 125
    )
    _, counts, rare = profiles()
    rows = [trial(str(77 + j), list(range(j)), []) for j in range(3)]
    rows.extend(
        trial("three" + str(i), [0, 20, 24], s)
        for i, s in enumerate(((1, -1, 1), (1, 1, -1)))
    )
    families = []
    for g, total in counts:
        t = sorted(y for y, v in rare.items() if v == g)
        if g > 1:
            slices = {}
            for i in range(24):
                slices.setdefault(tuple((y ^ t[0]) >> i & 1 for y in t), []).append(i)
            groups = list(slices.values())
            assert total == len(t) == 2 ** (len(groups) - 1)
            assert all(not x & 1 for x in t)
        else:
            groups = [[i] for i in range(24)]
            t = [0]
            assert all(v not in rare for v in [0, *[1 << i for i in range(1, 24)]])
        families.append(
            {"g": g, "groups": groups, "count": total, "representative": t[0]}
        )
        row = trial("held" + str(g), W, edge(t[0]))
        assert row["odd"] == FULL // g
        rows.append(row)
    return {"installations": rows, "classes": families, "proper": len(rare)}


if __name__ == "__main__":
    save(run())
