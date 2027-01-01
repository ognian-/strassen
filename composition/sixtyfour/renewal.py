"""Private buyer calendars with a public response alphabet."""

from fractions import Fraction as Q
from itertools import combinations, permutations, product

from ..sixtytwo.renewal_clients import inventory, read, sep
from ._write import emit

A = {64, 128, 170, 186, 191}
B = {8, 12, 42, 60, 63, 192, 240, 243}
C = {34, 42, 48, 51, 60, 63, 64, 128, 170, 186, 191, 192, 223}


def target(k, b):
    if k in A:
        return int(b == ((k >> 7) & 1))
    return 2 * int(b == ((k >> 7) & 1))


def clients():
    old = read("campaign63/renewal_clients")
    result = []
    stock, names = inventory(read("campaign60/clients"), False)
    for pos, table in enumerate(old):
        orders = []
        installed = {x for x, _ in table["opening"]}
        for y, X, _, arms in table["cells"]:
            price = min(len(p) for k, n, p in arms)
            masks = {k: n for k, n, p in arms if len(p) == price}
            expect = (
                (A if y in (1, 2, 3, 7, 35, 67) else B if y == 11 else C)
                if not pos
                else A
                if y < 184
                else (C - A) | {128}
            )
            assert set(masks) == expect
            words = []
            colours = {}
            for k, n in masks.items():
                assert n not in installed and n in names[k]
                for i, r in X:
                    t = target(k, (k >> i) & 1)
                    colours.setdefault(t, {})[i] = r
            common = [
                (i, j)
                for (i, _), (j, _) in combinations(X, 2)
                if all(sep(k, i, j) for k in masks)
            ]
            for t, states in sorted(colours.items()):
                forbid = installed | set(masks.values())
                use = [
                    (k, n) for k in sorted(stock) for n in names[k] if n not in forbid
                ]
                for mask in combinations(use, price):
                    if all(
                        sum(sep(k, i, j) for k, n in mask) > a + b
                        for (i, a), (j, b) in combinations(states.items(), 2)
                    ):
                        break
                else:
                    raise AssertionError((pos, y, t, states, price))
                words.append([t, sorted(states.items()), mask])
            orders.append([y, price, sorted(masks.items()), words, common])
        result.append(orders)
    return result


def clocks():
    M = {"a": A, "b": B, "c": C}

    def ok(w):
        return sorted(set.union(A, B, C).intersection(*(M[q] for q in w)))

    out = []
    for j in set(permutations("aaaaaabcc")):
        w = "".join(j)
        renew = [i for i in range(len(j) + 1) if ok(w[:i]) and ok(w[i:])]
        veto = [i for i in range(len(j)) if ok(w[:i] + w[i + 1 :])]
        out.append([w, renew, veto])
    return sorted(out)


def green():
    bins = read("campaign61/renewal_references")["green"]["bins"]
    scales = (Q(1), Q(3, 4), Q(5, 9))
    out = []
    for *_, v, t, m in bins:
        v, t, m = map(Q, (v, t, m))
        n = 0
        for g, rho, c in product(
            (Q(1, 2), Q(5, 8), Q(19, 24), Q(1)), (Q(1, 8), Q(2, 9), Q(1, 3)), scales
        ):
            a, b = g * v, g * rho * v
            Y = g * t + g * rho * (m - t)
            for x, y, z in [
                (b, a, 0),
                (c * (a - b), a, 0),
                (b, c * (a - b), scales.index(c) + 1 if c != scales[2] else 0),
            ]:
                if z or y < v / 2:
                    C = scales[z - 1] if z else scales[2]
                    h, f = x + y / C, x
                elif 3 * x <= y:
                    h, f = y, x
                else:
                    (C,) = [s for s in scales if Q(2, 3) <= x / y / s <= Q(7, 8)]
                    h, f = y, y - x / C
                assert (a, b) == (h, f) and t + (v * Y - h * t) / f == m
                n += 1
        out.append(n)
    collisions = []
    for g, b, c in [
        (Q(1, 2), Q(1, 8), 0),
        (Q(5, 8), Q(1, 8), Q(1)),
        (Q(19, 24), Q(1, 8), Q(3, 4)),
    ]:
        assert Q(1, 8) <= b / g <= Q(1, 3)
        assert (g if not c else (g - b) * c) == Q(1, 2)
        collisions.append([str(g), str(b / g), str(c)])
    return {"boards": out, "collision": collisions}


def pilots():
    # Keep every previously installed early and late answer, including
    # sign-blind obstructions, under the exact private-channel condition.
    out = []
    for panel, (p, plans) in zip(
        read("campaign62/renewal_marks"),
        read("campaign63/renewal")["marks"],
        strict=True,
    ):
        for r, (a, *modes) in zip(panel["arms"], plans, strict=True):
            assert a == r["a"]
            for blind, sides in enumerate(modes):
                for i, u in enumerate(sides):
                    if u is None:
                        out.append([p, a, blind, i, None])
                        continue
                    w, split, cal, _ = u
                    if blind:
                        assert cal == cal[::-1]
                    for g, (k, later) in enumerate(cal, 1):
                        assert k < w
                        if split is not None:
                            assert (k < split) == later
                        for z in r["both"]:
                            assert cal[(g * z) % p - 1][0] != k
                        for z in r["mixed"]:
                            b, t = cal[(g * z) % p - 1]
                            assert (0 if t else b) != k
                    out.append([p, a, blind, i, w])
    return out


def run():
    return {
        "clients": clients(),
        "clocks": clocks(),
        "green": green(),
        "calibration": pilots(),
    }


if __name__ == "__main__":
    emit(run)
