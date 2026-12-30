"""Translate the entire repair alphabet, not separate candidate pairs."""

from collections import Counter, defaultdict
from itertools import product
from math import gcd


def legal(N):
    return {
        ((a + b + c + d) % N, (a - b + c - d) % N, (a - c) % N, (b - d) % N)
        for a, b, c, d in product(range(N), repeat=4)
    }


def move(x, N):
    a, b, c, d = x
    return (a, -b % N, -d % N, c)


def fibres(N, mode, named):
    C = legal(N)
    F = defaultdict(set)
    blows = Counter()
    for x in C:
        for i, j in product(range(4), repeat=2):
            if mode == "one" and i != j:
                continue
            if mode in ("two", "positive") and i == j:
                continue
            if mode == "positive" and not (x[i] and x[j]):
                continue
            y = tuple(0 if k in (i, j) else x[k] for k in range(4))
            F[y, ((i, j) if named else ())].add(x)
            blows[
                0
                if y == x
                else 1
                if y not in C and tuple(t % 2 for t in y) not in low
                else 2
                if y not in C
                else 3
            ] += 1
    return F, [blows[i] for i in range(4)]


low = legal(2)


def price(F, N):
    def orbit(y, p):
        for r in range(1, 5):
            y = move(y, N)
            p = tuple(i if i < 2 else 5 - i for i in p)
            yield (y, p)

    limits = Counter()
    witnesses = {}
    for pos, Z in F.items():
        first = next(orbit(*pos))
        assert F[first] == {move(x, N) for x in Z}
        r = next(i for i, row in enumerate(orbit(*pos), 1) if row == pos)
        sizes = Counter()
        for x in Z:
            d = next(
                i // r
                for i, (y, _) in enumerate(orbit(x, ()), 1)
                if i % r == 0 and y == x
            )
            sizes[d] += 1
        for d, k in sizes.items():
            assert k % d == 0
            if k // d > limits[r, d]:
                limits[r, d] = k // d
                witnesses[r, d] = pos
    # z0 + 2*z1 + 4*z2. Full stabilizer and two-step stabilizer
    # supply all inequalities except for the total. Enumerate small prefix.
    m = max(map(len, F.values()))
    ds = (1, 2, 4)
    start = [limits[1, i] for i in ds]
    extra = sum(2 * i for i in limits.values()) + m + 4

    def plan(b, z):
        return all(
            sum(
                v * gcd(r, d) for d, v in zip(ds, z, strict=True) if d // gcd(r, d) == t
            )
            >= k
            for (r, t), k in limits.items()
        )

    best = next(
        (b, [x, y, z])
        for b in range(m, extra + 1)
        for z in range(start[2], b // 4 + 1)
        for y in range(start[1], (b - 4 * z) // 2 + 1)
        if (x := b - 4 * z - 2 * y) >= start[0] and plan(b, [x, y, z])
    )
    return {
        "ordinary": m,
        "equivariant": best,
        "constraints": [
            [r, d, k, witnesses[r, d]] for (r, d), k in sorted(limits.items())
        ],
    }


def succession(F):
    # At t=1, sharing a label between different fine observations costs
    # the maximum extension multiplicity at any one of them.
    need = defaultdict(Counter)
    for (y, p), Z in F.items():
        v = tuple(i % 2 for i in y)
        L = Counter(tuple(i % 2 for i in x) for x in Z)
        need[v, p] |= L
    rows = [sorted(S.values(), reverse=True) for S in need.values()]
    loads = [max(s[i] for s in rows if len(s) > i) for i in range(max(map(len, rows)))]
    return [len(loads), max(map(len, F.values())), sum(loads), loads]


def run():
    data = []
    for mode, named in product(("one", "two", "repeat", "positive"), (False, True)):
        F, events = fibres(4, mode, named)
        H = defaultdict(set)
        for (y, p), Z in F.items():
            H[tuple(i % 2 for i in y), p].update(tuple(i % 2 for i in x) for x in Z)
        data.append(
            [
                mode,
                named,
                price(H, 2),
                price(F, 4),
                succession(F),
                events,
                translate(H, F, price(H, 2)["equivariant"][0]),
            ]
        )
    return data


def rot(pos, N, k=1):
    y, p = pos
    for _ in range(k):
        y = move(y, N)
        p = tuple(i if i < 2 else 5 - i for i in p)
    return y, p


def period(pos, N):
    return next(i for i in (1, 2, 4) if rot(pos, N, i) == pos)


def translate(H, F, lowest):
    from itertools import permutations

    # Constraints for each proposed (coarse observation, parent colour) pair.
    need = defaultdict(Counter)
    load = defaultdict(Counter)
    lowkey = lambda x: tuple(i % 2 for i in x)
    for (y, p), Z in F.items():
        obs = (lowkey(y), p)
        stats = Counter(map(lowkey, Z))
        load[obs] |= stats
        for a in stats:
            r = max(period((y, p), 4), period((a, ()), 2))
            counts = Counter(
                max(1, period((x, ()), 4) // r) for x in Z if lowkey(x) == a
            )
            for d, z in counts.items():
                assert z % d == 0
                need[obs, a][r, d] = max(need[obs, a][r, d], z // d)
    informed = []
    if max(map(len, H.values())) == 2:
        L = sorted(
            [sorted(V.values(), reverse=True) for V in load.values() if len(V) == 2]
        )
        t = [max(q[i] for q in L) for i in (0, 1)]
        assert sum(t) >= max(max(V.values()) for V in load.values())
        informed = t

    # For each possible action on a cheapest first alphabet, combine the
    # lower requirements imposed by one representative of every low orbit.
    opt = None
    for c in range(lowest // 4 + 1):
        for b in range((lowest - 4 * c) // 2 + 1):
            k = 0
            P = []
            root = []
            cycles = [1] * (lowest - 4 * c - 2 * b) + [2] * b + [4] * c
            for j, l in enumerate(cycles):
                P.extend([*range(k + 1, k + l), k])
                k += l
                root.extend([j] * l)
            states = {tuple([0] * (6 * len(cycles)))}
            keys = [(1, 1), (1, 2), (1, 4), (2, 1), (2, 2), (4, 1)]
            for obs, Z in H.items():
                r = period(obs, 2)
                if obs != min(rot(obs, 2, j) for j in range(r)):
                    continue
                allowed = set()
                for assignment in permutations(range(lowest), len(Z)):
                    A = dict(zip(sorted(Z), assignment, strict=True))
                    req = [0] * (6 * len(cycles))
                    for x, t in A.items():
                        w = t
                        for _ in range(r):
                            w = P[w]
                        if A[rot((x, ()), 2, r)[0]] != w:
                            break
                        for key, size in need[obs, x].items():
                            i = 6 * root[t] + keys.index(key)
                            req[i] = max(req[i], size)
                    else:
                        allowed.add(tuple(req))
                states = {tuple(map(max, s, t)) for s, t in product(states, allowed)}
                if not states:
                    break
            for S in states:
                plan = []
                for j, l in enumerate(cycles):
                    g = S[6 * j : 6 * j + 6]
                    choices = []
                    for f in range(1 + max(g)):
                        for a in range(1 + (max(g) if l <= 2 else 0)):
                            for w in range(1 + (max(g) if l == 1 else 0)):
                                costs = [f, a, w]
                                if all(
                                    sum(
                                        y * gcd(t, r // l)
                                        for y, t in zip(costs, (1, 2, 4), strict=True)
                                        if t // gcd(t, r // l) == d
                                    )
                                    >= n
                                    for (r, d), n in zip(keys, g, strict=True)
                                    if n
                                ):
                                    choices.append((l * (f + 2 * a + 4 * w), l, costs))
                    plan.append(min(choices))
                B = sum(t[0] for t in plan), plan
                if opt is None or B < opt:
                    opt = B
    assert opt
    return {"earlier_sender_informed": informed, "equivariant_succession": opt}
