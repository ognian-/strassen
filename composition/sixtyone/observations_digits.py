"""Sharp depth and transfer between marked points in the physical charts."""

from collections import Counter
from functools import cache
from itertools import product
from math import comb

from ..fiftynine.ringshift import monomials, obstruction, rise, signed, strip
from ..fiftyseven.choicesbase import past
from ..fiftysix.facetreset import FACES, radial
from ..sixty.observations_divided import order, scale, subsets
from ..sixty.observations_joint import V, det, normal, witness
from .observations import emit

TREE = {
    2: (
        "-+-----000+-0--0-0--++-0-+-++-++-++0-0-",
        [8, 58, 63, 129],
        [[45, 46, 109, 128], [19, 28, 81, 127], [15, 20, 74, 128], [52, 57, 125, 128]],
    ),
    3: ("-+00", [18, 24, 25, 40], [[14, 15, 29, 39]]),
}


def face(k, labels):
    return [
        (-1) ** i * det([[V[j][s] for s in labels if s != t] for j in k])
        for i, t in enumerate(labels)
    ]


def branch(e):
    k = e["omission"]
    path, J, cuts = TREE[k]
    labels = [i for i in range(6) if i != k]
    r = 5 - k
    n, old, H, proof, previous = e["strict"]
    assert radial(n, H, k, proof[1]) == proof
    high = 89 if k == 2 else 26
    mod = (89, 13) if k == 2 else (29, 13)
    price = normal(k)
    W = {}
    for q in mod:
        a = [-(10**300)] * q
        a[0] = 0
        W[q] = [a]
        for j in range(1, 209):
            u, v = V[j][r], price(V[j])
            a = [max(a[i], a[(i - u) % q] + v, a[(i + u) % q] - v) for i in range(q)]
            W[q].append(a)
    out = witness(208)
    failures = []
    for j, ch in enumerate(old + path):
        i = 208 - j
        out = [v - ("-0+".index(ch) - 1) * w for v, w in zip(out, V[i], strict=True)]
        if i == n + 1:
            assert out == H
        for q in mod:
            if any(d * price(out) > W[q][i - 1][d * out[r] % q] for d in (-1, 1)):
                failures.append([i, q])
    m = n - len(path) - 1
    val = radial(m + 1, out, k, J)
    assert val[-1][-1] > val[-2]
    Q = [H]
    for j in range(n, m, -1):
        cap = comb(j, high + 1)
        Q = [
            [x - a * v for x, v in zip(row, V[j], strict=True)]
            for a in range(-1, 2)
            for row in Q
            if abs(row[r] - a * V[j][r]) <= cap
        ]
        assert len(Q) == previous[n - j][1]
    cert = []
    for points in cuts:
        h = face(points, labels)

        def val0(v, h=h):
            return abs(sum(x * v[i] for x, i in zip(h, labels, strict=True)))

        R = sum(val0(v) for v in V[1 : m + 1])
        new = [u for u in Q if val0(u) <= R]
        cert.append([points, h, R, len(Q), len(new)])
        Q = new
    assert not Q
    if k == 2:
        u = 168
        L = "-+-----000+-0--0-0--+0++"
        B = [56, 61, 136, 144]
        y = H
    else:
        u = 56
        L = ""
        B = None
        y = [
            x + sum(("-0+".index(old[208 - i]) - 1) * V[i][j] for i in range(45, 57))
            for j, x in enumerate(H)
        ]

    def passed(y, i):
        return all(s * price(y) <= W[q][i][s * y[r] % q] for q in mod for s in (-1, 1))

    Q = [(y, "")]
    assert passed(y, u)
    table = []
    for i in range(u, u - len(L) - 1, -1):
        R = []
        for h, s in Q:
            for a in range(-1, 2):
                v = [x - a * t for x, t in zip(h, V[i], strict=True)]
                if abs(v[r]) <= comb(i, high + 1) and passed(v, i - 1):
                    R.append((v, s + "-0+"[a + 1]))
        if i == u - len(L):
            v = next(x for x, s in Q if s == L)
            test = radial(i, v, k, B) if B else ["ancestor", proof]
            if B:
                assert test[-1][-1] > test[-2]
        table.append(len(R))
        Q = R
    assert not Q
    return {
        "extended": [u, L, test, table],
        "omit": 26 if k == 2 else 89,
        "root": n,
        "prior": old,
        "positive": path,
        "valuation": val,
        "moduli": mod,
        "early_failures": failures,
        "first_empty": n - m,
        "faces": cert,
    }


def purchase(Z, n, T):
    prices = dict(zip(Z, n, strict=True))
    seq = order(prices)

    def row(A):
        a = max([0] + [prices[x] - scale(x, A) for x in Z if x not in A])
        v = tuple(a + scale(x, A) for x in T)
        return a, v

    allcost = {A: row(A) for A in subsets(Z)}
    goal = tuple(min(v[i] for a, v in allcost.values()) for i in range(len(T)))
    exact = {}
    for A, (a, v) in allcost.items():
        mask = sum(
            1 << j for j, (x, y) in enumerate(zip(v, goal, strict=True)) if x == y
        )
        if mask:
            exact[mask] = (a, A)

    @cache
    def best(mask):
        if not mask:
            return ()
        return min(
            ((x, *best(mask & ~x)) for x in exact if x & (mask & -mask)),
            key=lambda t: (len(t), t),
        )

    optimum = []
    for prefix in [False, True]:

        def quote(A):
            a, v = allcost[A]
            cost = max(x - y for x, y in zip(v, goal, strict=True))
            return cost, len(A), a, A, v

        optimum.append(
            min(quote(A) for A in allcost if not prefix or set(A) == set(seq[: len(A)]))
        )
    menu = best((1 << len(T)) - 1)
    stock = next(
        S
        for S in subsets(Z)
        if all(
            any(set(A) <= set(S) and v[i] == x for A, (a, v) in allcost.items())
            for i, x in enumerate(goal)
        )
    )
    return {
        "goal": goal,
        "offers": optimum,
        "stock": stock,
        "menu": [[k, *exact[k]] for k in menu],
    }


def rounds(Z, p, T):
    counts = Counter(x % 25 for x in Z)
    assert len({x % 125 for x in (*Z, *T)}) == len(Z) + len(T)
    R = max(counts.values(), default=0)

    def k(j):
        return sum(min(x, j) for x in counts.values())

    r = max(j for j in range(R + 1) if k(j) + j <= p)
    alpha = len(Z) if r == R else p - r
    goal = tuple(alpha + min(counts[t % 25], r) for t in T)
    return goal, 0 if min(goal) == p else k(r)


def shared():
    cuts = {}
    for c in product(range(5), repeat=3):
        q = strip((2, *c))
        after = strip((3, *c))
        assert (q[2][0], after[2][0]) == (101, 141)
        assert all(q[j] == after[j] and q[j][0] % 5 != 1 for j in (7, 12, 6))
        assert (q[17][0] % 5 == 1) == (c[-1] >= 3) and q[17][1] % 5 != q[2][1] % 5
        Z = tuple(x for x, y in q if not y and x % 5 == 1)
        cuts[Z] = cuts.get(Z, 0) + 1
    rows = []
    for zeros, N in sorted(cuts.items()):
        for p in range(1, 7):
            tally = Counter()
            example = {}
            lengths = Counter()
            for Z in subsets(zeros):
                v = purchase(Z, [p] * len(Z), [101, 141])
                cost, greedy = (x[0] for x in v["offers"])
                goal, price = rounds(Z, p, [101, 141])
                assert v["goal"] == goal and len(v["stock"]) == price
                assert v["offers"][0][:2] == v["offers"][1][:2] == (0, price)
                lengths[price] += 1
                key = (cost, greedy, len(v["menu"]))
                tally[key] += 1
                if key not in example:
                    example[key] = [Z, v]
            rows.append(
                [
                    zeros,
                    N,
                    p,
                    [[*k, tally[k], example[k]] for k in sorted(tally)],
                    sorted(lengths.items()),
                ]
            )
    deep = []
    for d in (3, 5, 8):
        Z = [5**j for j in range(d)]
        n = [(i + 1) * d * d for i in range(d)]
        T = [x + 5 ** (a + 1) for x, a in zip(Z, n, strict=True)] + [2]
        v = purchase(Z, n, T)
        assert v["goal"] == tuple(n + [0]) and len(v["menu"]) == d + 1
        deep.append([Z, n, T, v])
    return {"strip": rows, "deep": deep}


def mobius(t, m):
    a = [t >> j & 1 for j in range(1 << m)]
    for i in range(m):
        for j in range(1 << m):
            if j >> i & 1:
                a[j] -= a[j ^ (1 << i)]
    return a


def ties():
    tables = past(60, "observations_controller")["types"]

    def collapse(t, pairs):
        return sum(
            ((t >> sum(x for i, x in enumerate(pairs) if j >> i & 1)) & 1) << j
            for j in range(1 << len(pairs))
        )

    R = []
    for q in ((1, 2, 4, 8), (3, 4, 8), (3, 12), (5, 10), (9, 6)):
        V = [collapse(t, q) for t, *_ in tables]
        # At first read 189 knows all but a free bit on d, if any.
        keys = [i for i, b in enumerate(q) if b & 7]
        n = 1 << len(keys)
        memory = len(
            {
                tuple(t >> j & 1 for t in V for j in range(i, 1 << len(q), n))
                for i in range(n)
            }
        )
        coeff = []
        for (t, *_), u in zip(tables, V, strict=True):
            z = [0] * (1 << len(q))
            for j, a in enumerate(mobius(t, 4)):
                z[sum(1 << i for i, b in enumerate(q) if j & b)] += a
            assert z == mobius(u, len(q))
            coeff.append(z)
        R.append([q, V, memory, coeff])
    moves = []
    for lo, hi, cost, _ in past(60, "observations_rings"):
        moves.append(
            [lo, hi, [r[0] for r in cost["moves"]], [r[3] for r in cost["moves"]]]
        )
    return {"types": tables, "settings": R, "moves": moves}


def powers(w, q, whole):
    w = [q, *w] if whole else w
    Y = [0 if whole else q // 2]
    mask = (2 << len(w)) - 1
    for i, c in enumerate(w):
        Y += [(v + (c << i)) & mask for v in Y]
    T = []
    for b in range(len(w) + 1):
        T.append(sum(((y >> b) & 1) << i for i, y in enumerate(Y)))
    H = [(1 << (1 << len(w))) - 1]
    for b in range(len(w) + 1):
        H += [v & T[b] for v in H]
    return [v for i, v in enumerate(H) if i.bit_count() <= 4]


def claim(w, U, whole):
    basis = {}

    def reduce(v, insert):
        while v:
            p = v.bit_length()
            if p not in basis:
                if insert:
                    basis[p] = v
                return False
            v ^= basis[p]
        return True

    results = []
    n = 9 + int(whole)
    words = [sum(((y >> b) & 1) << y for y in range(1 << n)) for b in range(n)]
    for q in U:
        for v in powers(w, q, whole):
            reduce(v, True)
        z = sum(1 << j for j, v in enumerate(words) if not reduce(v, False))
        results.append([q, len(basis), z])
        if not z:
            break
    return results


def tails():
    bank = past(60, "observations_tail")
    lows = bank["extension"]
    assert lows == signed(10)
    data = []
    for *w, _, _ in bank["tails"]:
        assert not obstruction(w, 4)
        control = []
        for q in lows:
            v, h = obstruction(w, 4, q // 2)
            mask = 0
            x = 0
            for i in rise(int(h, 16)):
                y = (q // 2 + sum(a << j for j, a in enumerate(w) if i >> j & 1)) & 1023
                mask ^= monomials(y)
                x ^= i
            assert x == v and all(t.bit_count() > 4 for t in rise(mask))
            control.append([q, v, h])
        data.append([w, control, claim(w, lows, False), claim(w, lows, True)])
    return data


def run():
    base = witness(208)
    six = radial(208, base, -1, dict(FACES)[-1])
    assert six[-1][-1] < six[-2]
    return {
        "six": six,
        "branches": [branch(row) for row in past(60, "observations_joint")],
        "shared": shared(),
        "ties": ties(),
        "tails": tails(),
    }


if __name__ == "__main__":
    emit(run)
