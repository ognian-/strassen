"""LXI. The next local discrepancy, from actual rational twists."""

import json
from collections import Counter
from fractions import Fraction as Q
from itertools import product

from ..sixty.drift import emit
from ..sixty.node import SOURCE, P, closure, inv, mul, typ


def gap():
    # f(left) - f(right) on a changed same-order conjugacy class.
    difference = {
        "21111": 4,
        "222": -4,
        "2211": -4,
        "6": -1,
        "321": 1,
        "3111": 3,
        "33": -3,
    }
    ledger = json.loads(SOURCE.read_text())["cosets"]
    assert len(ledger) == 55
    candidates = []
    tested = 0
    for order, gens, *_ in ledger:
        group = closure([P[k] for k in gens])
        assert len(group) == order
        eligible = {x for x in group if typ(x) in difference}
        classes = []
        while eligible:
            x = min(eligible)
            orbit = {mul(mul(g, x), inv(g)) for g in group}
            eligible -= orbit
            classes.append((x, typ(x), orbit))
        for flags in product((False, True), repeat=len(classes)):
            tested += 1
            ch = {
                x: difference[t]
                for b, (_, t, S) in zip(flags, classes, strict=True)
                if b
                for x in S
            }
            new = sum(abs(a) > 1 for a in ch.values())
            if not order < 8 * new < 2 * order:
                continue
            if sum(ch.values()) % order or sum(x * x for x in ch.values()) % order:
                continue
            if any(ch.get(x, 0) != ch.get(inv(x), 0) for x in ch):
                continue
            if any(
                3 * ch.get(x, 0) != ch.get(mul(x, x), 0)
                or (x in ch and ch.get(mul(x, mul(x, x)), 0) != 4 * ch[x])
                for x, t, _ in classes
                if t in ("6", "321")
            ):
                continue
            if any(mul(x, x) in ch and typ(x) in ("411", "42") for x in group):
                continue
            # A normalizer acting by a quarter turn excludes every nontrivial
            # character of the two commuting order-three generators in degree 3.
            order3 = next(x for x in ch if typ(x) in ("3111", "33"))

            def rotates(x, g):
                y = mul(mul(g, x), inv(g))
                return (
                    y not in (x, inv(x))
                    and mul(x, y) == mul(y, x)
                    and mul(mul(g, y), inv(g)) == inv(x)
                )

            rotating = next(
                (P.index(g) for g in sorted(group) if rotates(order3, g)), None
            )
            if rotating is None:
                assert order == 18 and new == len(ch) == 4
                # Recover the two order-three lines moved in the first projection.
                planes = {x for x in group if typ(x) in ("3111", "33")}
                assert len(planes) == 8
                assert all(
                    mul(mul(g, x), inv(g)) == inv(x)
                    for g in group - planes - {P[0]}
                    for x in planes
                )
            candidates.append([gens, order, new, len(ch), P.index(order3), rotating])
    assert candidates and any(v[-1] is None for v in candidates)
    return {"tested": tested, "survivors_before_rotation": candidates}


def bolza():
    # Enumeration of allowed sizes of subdirect flip kernels above the axis identity.
    options = []
    for q in (1, 2, 3, 6):
        dimensions = (0, 2) if q % 3 == 0 else (0, 1, 2)
        for i, j in product(dimensions, repeat=2):
            for d in range(max(i, j), i + j + 1):
                if q % 3 == 0 and d % 2:
                    continue
                value = Q(1, 2**i) + Q(1, 2**j) - Q(2, 2**d)
                if value:
                    options.append((q, i, j, d, value / q))
    below = [r for r in options if r[-1] < Q(1, 8)]
    assert below == [(6, 2, 2, 4, Q(1, 16))]
    return {"strict_old": below, "values": sorted({v[-1] for v in options})}


def geometry():
    hist = Counter()
    for inside, x, y in product((False, True), range(3), range(3)):
        bits = []
        sums = []
        for j in range(3):
            labels = []
            for sign in (1, -1):
                d = (y + j * x) * sign % 3
                if not inside:
                    nodes, trace = 4, 2
                else:
                    nodes = 4 ** (int(d == 0) + int(d == x))
                    trace = 4 if (x - 2 * d) % 3 == 0 else 1
                sums.append(nodes + trace)
                labels.append(int(nodes == 4))
            assert (labels[0] != labels[1]) == (
                inside and x != 0 and (y + j * x) % 3 != 0
            )
            bits.append("".join(map(str, labels)))
        assert len(set(sums)) == 1
        hist[" ".join(bits)] += 1
    assert sorted(hist.values()) == [2, 2, 2, 3, 9]
    return dict(sorted(hist.items()))


def inspection():
    patterns = ["11", "10", "01"]
    loss = []
    for truth, side in product(patterns, (0, 1)):
        possible = [s for s in patterns if s[side] == truth[side]]
        loss.append([truth, side, possible, len(possible) > 1])
    assert sum(v[-1] for v in loss) == 4
    return loss


def powers(a, p, m):
    r, s = 2, a
    for _ in range(m):
        yield s
        r, s = s, a * s - p * r


def curve(p, a, degree):
    a %= p
    squares = {x * x % p for x in range(p)}

    def chi(v):
        return 0 if v % p == 0 else (1 if v % p in squares else -1)

    def elliptic(d):
        return -sum(chi(x**3 + d * d) for x in range(p))

    traces = [elliptic(z) for z in (2 * pow(a, -1, p), 8 * a)]
    ca = -1 - sum(chi((x**3 + a) * (x**3 + 4 * a)) for x in range(p))
    assert ca == sum(traces)

    def shape(c):
        return (
            (2, 1)
            if p % 3 == 2
            else (1, 1, 1)
            if pow(-c, (p - 1) // 3, p) == 1
            else (3,)
        )

    shape0 = shape(a) + shape(4 * a)
    rows = []
    for n, (s, t) in enumerate(
        zip(*(powers(x, p, degree) for x in traces), strict=True), start=1
    ):
        q = p**n
        fixed = sum(h for h in shape0 if n % h == 0)
        pairs = sum(h for h in shape0 if 2 * n % h == 0 and n % h != 0) // 2
        f = 1 + fixed * (fixed - 1) // 2 + pairs
        b = 2 * q + s * t
        rows.append((b + q * f, f))
    return rows, ca


def readings():
    records = []
    for p in (
        5,
        7,
        11,
        13,
        17,
        19,
        23,
        29,
        31,
        37,
        41,
        43,
        47,
        53,
        59,
        61,
        67,
        71,
        73,
        79,
        83,
        89,
        97,
        103,
        109,
        127,
        139,
        151,
        157,
        163,
        181,
        193,
        199,
    ):
        data = [
            curve(p, z, 12)
            for j in range(3)
            for a in (3 * 2**j,)
            for z in (a, pow(a, -1, p))
        ]
        assert all(len({r[n][0] for r, _ in data}) == 1 for n in range(12))
        nodes = [r[0][1] for r, _ in data]
        if set(nodes) == {1, 4}:
            assert nodes.count(1) == 2
            assert all(
                (r[n - 1][1] == v if n % 3 else r[n - 1][1] == 16)
                for n in range(1, 13)
                for (r, _), v in zip(data, nodes, strict=True)
            )
        records.append([p, [a for _, a in data], nodes, data[0][0][0][0]])
    assert len({tuple(r[2]) for r in records}) >= 5
    return records


def run():
    return {
        "gap": gap(),
        "bolza": bolza(),
        "geometry": geometry(),
        "lost": inspection(),
        "twelve_powers": readings(),
    }


if __name__ == "__main__":
    emit(run())
