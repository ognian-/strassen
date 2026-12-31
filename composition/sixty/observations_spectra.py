"""Directed tie lifts and a phase-wide obstruction on the double packets."""

from functools import reduce
from itertools import combinations, combinations_with_replacement, permutations
from operator import xor

from ..fiftynine.shortedits import flats
from ..fiftysix.commonorbit import directed, signvec, support, transfers
from ..fortyseven.common import past


def size(l):
    return 6 * l - 2 * sum(j.bit_count() for j in range(l))


def costcases():
    rows = []
    for k in range(2, 5):
        for L in combinations_with_replacement(range(1, 25), k):
            rem = 24 - sum(size(x) - x for x in L)
            if rem < sum(max(0, 2 * x - sum(L)) for x in L) or sum(L) < 5:
                continue
            rows.append([L, rem])
    assert max(sum(x[0]) for x in rows) == 8
    types = set()
    for g in permutations(range(4)):
        o = sum(
            bool((x ^ g[x]) & b) and bool((x ^ b ^ g[x ^ b]) & b)
            for b in (1, 2)
            for x in range(4)
            if x & b == 0
        )
        l = sum((x ^ y).bit_count() for x, y in enumerate(g)) // 2
        for a in range(2):
            h = [(x >> 1) ^ ((x & 1) * a) for x in range(4)]
            K = [x for x in range(4) if h[x] != h[g.index(x)]]
            single = len(K) == 2 and K[0] ^ K[1] != 2
            delta = reduce(xor, K, 0)
            if not o:
                assert delta in (0, 3)
            if single:
                assert l + o >= 2
            if len(K) == 2 and not single:
                assert o
            types.add((o, l, len(K), delta))
    return [rows, sorted(types)]


def near(U, f):
    """Directed cycles on 128 positions with <=2 units beyond the ten compulsory moves."""
    K = frozenset(v | t for v in U for t in (0, 64))
    z = [-v if i in K else v for i, v in enumerate(f)]
    used = {}

    def next_step(head, c, free, b):
        extra = (
            (i for i in range(128) if i not in K and i not in used and i != c)
            if b
            else ()
        )
        for d in (head, *sorted(free), *extra):
            if c == d or f[c] != z[d]:
                continue
            loss = (d ^ c).bit_count() - (d in K)
            if loss > b:
                continue
            used[c] = d
            left = free - {d}
            if d != head:
                yield from next_step(head, d, left, b - loss)
            elif left:
                a = min(left)
                yield from next_step(a, a, left - {a}, b - loss)
            else:
                yield used
                if b == loss + 2:
                    for a in range(128):
                        if a in K:
                            continue
                        for j in (1, 2, 4, 8, 16, 32):
                            e = a ^ j
                            if e > a and e not in K and f[a] == f[e]:
                                used[a] = e
                                used[e] = a
                                yield used
                                del used[a], used[e]
            del used[c]

    a = min(K)
    yield from next_step(a, a, K - {a}, 2)


def endpoints():
    word = transfers()["01022313324"][7]
    h = signvec(word, 0, 64)
    assert h[::-1] == signvec(word, 7, 64)
    f = h + [-x for x in h]
    data = []
    unit = sum(1 << (8 * i) for i in range(64))
    base = 128 * unit
    R = [
        sum(v * (-1) ** ((i & j).bit_count()) << (8 * j) for j in range(64))
        for i, v in enumerate(h)
    ]
    W = base + sum(R)
    for i, j, k, r in combinations(range(64), 4):
        s = i ^ j ^ k ^ r ^ 13
        if s <= r:
            continue
        x = (W - 2 * (R[i] + R[j] + R[k] + R[r] + R[s])) ^ base
        bound = ((x | ((x | base) - unit)) & base).bit_count()
        if bound < 24:
            U = (i, j, k, r, s)
            assert bound == support([-v if a in U else v for a, v in enumerate(h)])
            data.append([U, bound])
    assert len(data) == 55
    bigger = []
    for I in combinations([1, 2, 4, 8, 16, 32], 3):
        U = sorted(13 ^ reduce(xor, x) for l in (1, 2, 3) for x in combinations(I, l))
        bigger.append([U, support([-v if a in U else v for a, v in enumerate(h)])])
    assert min(t for _, t in bigger) >= 24
    # Independent baseline on the half-difference. A flat's orthogonal half costs 8.
    control = [0, 0]
    best = [64, 64]
    for C in flats():
        t = reduce(xor, (i for i, v in enumerate(h) if i not in C and v < 0), 0)
        for k in (0, 1):
            if (k == 0 and t) or (k and t in C):
                continue
            control[k] += 1
            r = support(
                [0 if i in C else -x if k and t == i else x for i, x in enumerate(h)]
            )
            best[k] = min(best[k], r)
    assert control == [242, 9845] and best == [22, 16]
    out = []
    for U, bound in data:
        count = 0
        ok = []
        for step in near(U, f):
            count += 1
            price = 0
            axes = (1, 2, 4, 8, 16, 32, 64)
            for b in axes:
                S = {x for x, y in step.items() if (x ^ y) & b}
                price += sum(
                    1 if j != b else -1 for x in S for j in axes if x ^ j not in S
                )
            if price > 48:
                continue
            g = [step.get(i, i) for i in range(128)]
            assert all(y == (x ^ 64 if x % 64 in U else x) for x, y in enumerate(g)), (
                U,
                step,
            )
            assert directed(g)[0] == 992
            assert support([f[x] for x in g]) == bound
            rev = [127 ^ y for y in reversed(g)]
            w = h[::-1] + [-x for x in reversed(h)]
            assert (
                directed(rev) == directed(g) and support([w[x] for x in rev]) == bound
            )
            ok.append([directed(g), g, rev])
        assert len(ok) <= 1
        out.append([U, bound, count, ok])
    return {"flats": [control, best], "lifts": out, "cubes": bigger}


def audit(g):
    residue = [
        reduce(xor, (g[x] ^ g[x + 64] for x in range(i, 64, 42))) for i in range(42)
    ]
    assert set(residue) == {64}
    high = []
    for b in range(7):
        high.append(reduce(xor, (v for i, v in enumerate(g) if not i >> b & 1)))
    assert set(high) <= {0, 64} and 64 in high
    assert sum(any((x & h).bit_count() % 2 for h in high) for x in range(128)) == 64
    records = []
    for i, w in transfers()["labels"].items():
        for j in range(42):
            h = signvec(w, j, 64)
            z = [0] * 128
            for y, v in zip(g, h + [-x for x in h], strict=True):
                z[y] = v
            assert reduce(xor, (y for y, r in enumerate(z) if r < 0)) == 0
            records.append([i, j, support(h), support(z)])
    return {
        "g": g,
        "work": directed(g),
        "degree": high,
        "before_after": records,
        "drops": sum(a > b for _, _, a, b in records),
    }


def exchange():
    g = past(59, "renewals")["spectra"]["permutation"]
    T = transfers()["labels"]
    # Pair 0 must move high. Swap with 8 to make that one obstruction disappear.
    swap = [y ^ 32 if y % 64 // 4 in (0, 8) else y for y in g]
    U = [22 + i for i in range(20) if (1 + 386 * 1024) >> i & 1]
    for x in U:
        swap[x], swap[x + 64] = swap[x + 64], swap[x]
    panel = []
    for i, j in [(4, 20), (4, 13), (1, 6), (1, 21), (3, 39), (1, 17), (5, 15)]:
        h = signvec(T[i], j, 64)
        [a] = [r for r in range(11) if h[2 * r] != h[2 * r + 1]]
        panel.append([i, j, a, support(h), h[22:42]])
    distances = [
        [sum(x != y for x, y in zip(z[-1], w[-1], strict=True)) for z in panel]
        for w in panel
    ]
    minima = []
    for q in range(8):
        minima.append(
            min(
                support(
                    [
                        1 - 2 * (m >> j & 1) if j <= 10 and j != q else 0
                        for j in range(16)
                    ]
                )
                for m in range(2048)
                if not (m >> q & 1)
            )
        )
    assert minima == [10] * 8
    variants = [audit(g), audit(swap)]
    return {
        "obstruction": panel,
        "distance": distances,
        "same_slope": minima,
        "variants": variants,
    }


def run():
    return {"cost": costcases(), "threshold": endpoints(), "exchange": exchange()}
