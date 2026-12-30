"""Two context tests on the rotation gadget and the XLIX merge archive.

Run python3 -B pilot.py [checkout]. Only the standard library is required.
"""

import json
import sys
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from math import factorial
from pathlib import Path

ROOT = Path(
    sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
).expanduser()


def bits(s):
    while s:
        x = s & -s
        yield x
        s ^= x


def labels(mask):
    return "".join(chr(96 + x.bit_length()) for x in bits(mask))


def mask(xs):
    return sum(1 << j for j in xs)


def conflicts(good, n):
    return {
        s for s in range(1, 1 << n) if not good(s) and all(good(s ^ x) for x in bits(s))
    }


def building(atoms, n):
    b = set(atoms) | set(bits((1 << n) - 1))
    pending = list(b)
    while pending:
        t = pending.pop()
        for s in list(b):
            if t & s and (t | s) not in b:
                b.add(t | s)
                pending.append(t | s)
    return b


def leaf_counts(b, n):
    # Recursion by root, with a product over disjoint components.
    @cache
    def visit(s):
        if not s:
            return Counter({0: 1})
        if s & (s - 1) == 0:
            return Counter({s: 1})
        ans = Counter()
        if s in b:
            for x in bits(s):
                ans.update(visit(s ^ x))
        else:
            comp = 0
            for t in b:
                if t & s == t and t & (s & -s):
                    comp |= t
            assert comp in b and comp != s
            for x, m in visit(comp).items():
                for y, t in visit(s ^ comp).items():
                    ans[x | y] += m * t
        return ans

    return visit((1 << n) - 1)


def summarize(name, good, n):
    circuits = conflicts(good, n)
    b = building(circuits, n)
    c = leaf_counts(b, n)
    print(
        name,
        "minimal obstructions by size",
        dict(sorted(Counter(x.bit_count() for x in circuits).items())),
    )
    print(
        "  building members",
        len(b),
        "vertices",
        sum(c.values()),
        "leaf sets",
        len(c),
        "fiber size -> count",
        dict(sorted(Counter(c.values()).items())),
    )
    return circuits, b, c


P = 349


def rref(rows):
    basis = {}
    for i, raw in enumerate(rows):
        v = [x % P for x in raw] + [int(i == j) for j in range(len(rows))]
        for k, r in basis.items():
            f = v[k]
            if f:
                v = [(a - f * b) % P for a, b in zip(v, r)]
        k = next((k for k in range(len(raw)) if v[k]), None)
        if k is not None:
            basis[k] = [x * pow(v[k], -1, P) % P for x in v]
    return basis


def rank(rows):
    return len(rref(rows))


def readout(basis, v):
    # Carry every installed product separately.
    n = len(v)
    r = list(v) + [0] * len(basis)
    for k, b in basis.items():
        f = r[k]
        r = [(a - f * c) % P for a, c in zip(r, b)]
    assert not any(r[:n])
    return [(-v) % P for v in r[n:]]


def samples():
    roots = [x for x in range(P) if (4 * x**3 - 4 * x - 1) % P == 0]
    assert len(roots) == 3
    w = next(x for x in range(2, P) if pow(x, 3, P) == 1)
    ii = next(x for x in range(2, P) if x * x % P == P - 1)

    def real(z, zb):
        return (z + zb) * pow(2, -1, P) % P

    def imag(z, zb):
        return (z - zb) * pow(2 * ii, -1, P) % P

    # a,b,c on the first line, then d,e,f and g,h,i.
    pts = [
        (t, t * pow(w, k, P) % P, t * pow(w, -k, P) % P)
        for k in range(3)
        for t in roots
    ]

    def powerrow(t, z, zb, opposite):
        return [
            (pow(z, i, P) * pow(z if opposite else zb, j, P) * pow(t, -1, P)) % P
            for i, j in product(range(3), repeat=2)
        ]

    def stack(p, opposite):
        t, z, zb = p
        return powerrow(t, z, zb, opposite) + powerrow(t, zb, z, opposite)

    E = [stack(p, True) for p in pts]
    D = [powerrow(*p, False) for p in pts]
    assert rank(D) == 9

    # Original real scalar products, independently expanded on all 36 monomials.
    def rawslot(p, turn):
        t, z, zb = p
        lam, mub = [(1, 1), (1 + ii, 1 - ii), (ii, -ii), (1 + 2 * ii, 1 - 2 * ii)][turn]

        def linear(s, b):
            vals = []
            for h in range(3):
                x, y = pow(z, h, P) * s, pow(zb, h, P) * b
                vals.extend([real(x, y), -imag(x, y)])
            return vals

        return [
            u * v * pow(t, -1, P) * pow([1, 2, 1, 5][turn], -1, P) % P
            for u in linear(lam, mub)
            for v in linear(mub, lam)
        ]

    def target(p):
        t, z, zb = p
        vals = []
        for i, j in product(range(6), repeat=2):
            x = pow(z, i // 2, P) * pow(zb, j // 2, P) * pow(ii, i % 2 - j % 2, P)
            y = pow(zb, i // 2, P) * pow(z, j // 2, P) * pow(ii, j % 2 - i % 2, P)
            vals.append(real(x, y) * pow(2 * t, -1, P) % P)
        return vals

    return E, [[rawslot(p, j) for j in range(4)] for p in pts], [target(p) for p in pts]


def rotation():
    E, raw, ys = samples()
    slots = [r[:3] for r in raw]
    assert all(
        [(a - b) * pow(2, -1, P) % P for a, b in zip(r[0], r[2])] == x
        for r, x in zip(slots, ys)
    )
    full = 511
    ranks = {s: rank([E[i] for i in range(9) if s >> i & 1]) for s in range(512)}
    assert ranks[full] == 6
    circ, _b, cf = summarize(
        "third products kept", lambda s: ranks[s] == s.bit_count(), 9
    )
    dc, _db, df = summarize("third products omitted", lambda s: ranks[s ^ full] == 6, 9)
    assert set(cf) == {full ^ t for t in df}
    print("  pairs over matching bases", sum(k * df[full ^ s] for s, k in cf.items()))
    # For every priority permutation compute its stable split by matroid greedy.
    # Decreasing priority, accepted in the forward pass, rejected in reverse.
    all_pairs = Counter()
    for order in permutations(tuple(bits(full))):
        cur = 0
        kept = []
        rejected = []
        for x in order:
            (kept if ranks[cur | x] > ranks[cur] else rejected).append(x)
            cur |= x
        all_pairs[tuple(kept + rejected)] += 1
    assert (
        len(all_pairs)
        == sum(k * df[full ^ s] for s, k in cf.items())
        == 75 * factorial(3) * factorial(6)
    )
    print(
        "  pairs by number of representing orders",
        dict(sorted(Counter(all_pairs.values()).items())),
    )
    assert Counter(all_pairs.values()) == {1: 285120, 2: 38880}
    assert set(cf.values()) == {6} and set(df.values()) == {720}
    print("  primal circuits", sorted(map(labels, circ)))
    bad = {t for t in dc if t.bit_count() == 3}
    assert sorted(map(labels, bad)) == [
        "abc",
        "aei",
        "afh",
        "bdi",
        "bfg",
        "cdh",
        "ceg",
        "def",
        "ghi",
    ]
    print("  forbidden triples", sorted(map(labels, bad)))
    rows = []
    for T in combinations(range(9), 3):
        t = mask(T)
        bank = [s for j, r in enumerate(slots) for s in r[: 2 + (j not in T)]]
        a = rref(bank)
        assert len(a) == 18 + ranks[t ^ full]
        scores = []
        if len(a) == 24:
            for j in T:
                co = readout(a, ys[j])
                assert [
                    sum(c * r[k] for r, c in zip(bank, co)) % P for k in range(36)
                ] == ys[j]
                scores.append(sum(bool(x) for x in co))
        level = max(Counter(j % 3 for j in T).values())
        rows.append((labels(t), level, len(a), sorted(scores), df[t], cf[t ^ full]))
    pop = Counter((k, r, tuple(v)) for _, k, r, v, _, _ in rows)
    print(
        "  max radius multiplicity, bank rank, individual readout costs -> count",
        dict(pop),
    )
    assert pop == {
        (3, 24, (13, 13, 13)): 3,
        (2, 24, (11, 11, 13)): 54,
        (1, 24, (11, 11, 11)): 18,
        (1, 23, ()): 9,
    }

    def cut(s):
        return ranks[s] + ranks[full ^ s] - 6

    @cache
    def width(s):
        if s.bit_count() <= 1:
            return cut(s)
        a = (s - 1) & s
        best = 10
        while a:
            if a & (s & -s):
                best = min(best, max(width(a), width(s ^ a)))
            a = (a - 1) & s
        return max(cut(s), best)

    assert width(full) == 2
    print("  minimum binary tree cut width", width(full))
    print(
        "  triple cut distribution",
        dict(Counter(cut(s) for s in range(512) if s.bit_count() == 3)),
    )
    return rows


def metrics():
    # z = x - i y. Rank is unaffected by reflecting all y.
    pts = [(0, 1), (0, 2), (1, 1), (2, 1), (0, 3), (0, 4)]

    def good(s):
        return (
            rank(
                [[1, x, y, x * x + y * y] for j, (x, y) in enumerate(pts) if s >> j & 1]
            )
            == s.bit_count()
        )

    c, _b, f = summarize("six candidate metrics", good, 6)
    print("  metric conflicts", sorted(map(labels, c)))
    assert {labels(s) for s in c} == {"abef", "bcde", "acdef", "abcdf"}
    assert len(f) == 13 and sum(f.values()) == 26


def histories(start):
    def visit(state, events):
        advanced = False
        for (u, p), (v, q) in combinations(state, 2):
            if sum(x != y for x, y in zip(p, q)) > 1:
                continue
            assert p != q  # no zero erasures on this archive
            advanced = True
            r = tuple(x if x == y else x ^ y for x, y in zip(p, q))
            yield from visit(
                [(s, h) for s, h in state if s not in (u, v)] + [(u | v, r)],
                events + (u | v,),
            )
        if not advanced:
            yield events

    return set(visit([(1 << j, p) for j, p in enumerate(start)], ()))


def is_matroid(cs):
    return all(
        any(z & (x | y) == z and not z & e for z in cs)
        for x, y in combinations(cs, 2)
        for e in bits(x & y)
    )


def merges():
    sample = json.loads((ROOT / "artifacts/campaign49/obstructions.json").read_text())
    assert len(sample) == 28
    counts = Counter()
    rounds = Counter()
    for j, (_, record) in enumerate(sample, 1):
        start = record[-1]
        h = histories(start)
        n = len(start)
        assert sorted({n - len(s) for s in h}) == [2, 3]
        supports = sorted({x for row in h for x in row})
        false = building(supports, n) - set(supports) - set(bits((1 << n) - 1))
        assert false

        def depth(row):
            return max(sum(1 for y in row if x & y == x) for x in row)

        rounds[min(depth(r) for r in h if len(r) == n - 2)] += 1
        if j in (1, 28):
            print(
                "  terminal histories", j, sorted([".".join(map(labels, r)) for r in h])
            )
        plans = []
        for full in [False, True]:
            actions = [x for x in supports if full or x.bit_count() == 2]
            m = len(actions)
            fr = {mask([k for k, x in enumerate(actions) if x in row]) for row in h}

            def good(t, fr=fr):
                return any(t & u == t for u in fr)

            cs = conflicts(good, m)
            b = building(cs, m)
            forest = leaf_counts(b, m)
            maxsets = {t for t in fr if all(t & u != t or u == t for u in fr)}
            if not full:
                assert all(
                    good(t)
                    == all(
                        not x & y
                        for x, y in combinations(
                            [actions[k] for k in range(m) if t >> k & 1], 2
                        )
                    )
                    for t in range(1 << m)
                )
            # The last element in each minimal conflict determines the greedy set.
            outcomes = {}
            for perm in permutations(range(m)):
                taken = 0
                for i in perm:
                    if good(taken | 1 << i):
                        taken |= 1 << i
                assert taken in maxsets
                end = tuple(
                    max((i for i in perm if x >> i & 1), key=perm.index)
                    for x in sorted(cs)
                )
                assert outcomes.setdefault(end, taken) == taken
                leaves = ((1 << m) - 1) ^ mask(set(end))
                assert leaves in forest
                if is_matroid(cs):
                    assert leaves == taken
            costs = sorted(
                {
                    n
                    - max(
                        len(row)
                        for row in h
                        if all(x in row for i, x in enumerate(actions) if t >> i & 1)
                    )
                    for t in maxsets
                }
            )
            plans.append(
                (len(actions), is_matroid(cs), sum(forest.values()), tuple(costs))
            )
            if j in (1, 24, 27, 28):
                print(
                    "case",
                    j,
                    "all events" if full else "initial",
                    [labels(x) for x in actions],
                    "minimal conflicts",
                    [
                        tuple(labels(actions[i]) for i in range(m) if x >> i & 1)
                        for x in sorted(cs)
                    ],
                    "plan",
                    plans[-1],
                )
        counts[len(false), *plans] += 1
    assert rounds == {2: 27, 1: 1}
    print("minimum synchronous rounds for two terms", dict(rounds))
    print(
        "28 witnesses: false unions, (events, matroid, vertices, terminal prices) at initial and full"
    )
    for case, total in counts.items():
        print(case, "->", total)


def reference():
    import ast

    tree = ast.parse((ROOT / "hub_composition.py").read_text())
    (raw,) = [
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "STRASSEN"
    ]

    def form(f):
        return [f.get(x, 0) for x in product((1, 2), repeat=2)]

    out = list(zip(*(form(t[2]) for t in raw)))
    assert rank(out) == 4

    def qrank(s):
        return rank(out + [[int(1 << i == x) for i in range(7)] for x in bits(s)]) - 4

    rr = {s: qrank(s) for s in range(128)}
    c, b, f = summarize(
        "one block of the reference 28", lambda s: rr[s] == s.bit_count(), 7
    )
    assert c == {10, 20, 96} | {
        mask([0, i, j, k]) for i, j, k in product([1, 3], [2, 4], [5, 6])
    }
    assert len(b) == 37 and len(f) == 20
    print(
        "  reference 28: four blocks, projected rank",
        4 * rr[127],
        "combined vertices",
        sum(f.values()) ** 4,
    )


if __name__ == "__main__":
    assert __debug__
    cases = rotation()
    assert len(cases) == 84
    metrics()
    merges()
    reference()
