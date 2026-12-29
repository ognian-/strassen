"""A marked axis experiment. A Boolean answer at each signed comparison."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..lvii_pilot.loops import chain_diagram, incidence_cycles
from .chains import levels
from .names import Grid

SETTINGS = [(5, 7, 2), (7, 11, 3), (29, 37, 6)]


def compile_gate(chain):
    size, _, gates = chain_diagram(chain)
    # Repurpose the last slot as the multiple, no restriction to zero.
    # A final signed test with the other input costs one gate and no loop.
    loops = incidence_cycles(
        size + len(gates),
        ((size + j, i) for j, t in enumerate(gates) for i in t),
    )
    assert loops == len(chain) - 1
    return loops, len(gates) + 1, gates


def menu(p, q, b, words):
    # A test hits one possible residue ratio on each side.
    choices = {}
    for d, e, m in product([1, -1], [1, -1], range(1, p)):
        a = words[m]
        loops, gates, _ = compile_gate(a)
        if loops > b:
            continue
        x, y = (pow(m, d, z) * e % z for z in [p, q])
        choice = loops, gates, m, d, e
        choices[x, y] = min(choice, choices.get((x, y), choice))
    return dict(sorted(choices.items()))


def read(G, a, probe, x, y, multiples, minus):
    _, _, m, d, sign = probe
    if d < 0:
        x, y = y, x
    z = multiples[x, m]
    # The test needs only the Boolean "stays on this layer". For
    # positive sign the equation is z = y + w. For negative, z + y = w.
    c = G.add[z][minus[y] if sign > 0 else y]
    return int(G.at[c] != a)


def blinded(G, p, q, K, height, words):
    out = []
    for prime in (p, q):
        a = G.layer[prime**height]
        points = G.blocks[a]
        minus = {x: next(y for y in points if G.add[x][y] == G.zero) for x in points}
        multiples = {}
        last = Counter()
        for x in points:
            for m in range(1, p):
                _, _, gates = compile_gate(words[m])
                labels = [x] + [G.zero] * (2 * len(gates))
                pos = 0
                for l, r, pos in gates:
                    labels[pos] = G.add[labels[l]][labels[r]]
                    assert G.at[labels[pos]] == a
                multiples[x, m] = labels[pos]
            z = G.add[multiples[x, p - 1]][x]
            last[G.value[G.at[z]]] += 1
        assert last == {prime ** (height - int(prime == p)): len(points)}
        seen = Counter(
            tuple(read(G, a, probe, x, y, multiples, minus) for probe in K.values())
            for x, y in product(points, repeat=2)
        )
        side = int(prime == q)
        expected = {
            tuple(int(pair[side] == k) for pair in K): len(points) ** 2 // (prime - 1)
            for k in range(1, prime)
        }
        assert seen == expected
        out.append(
            {
                "axis": prime,
                "order": prime**height,
                "single": sorted(last.items()),
                "pairs": sum(seen.values()),
                "per_profile": sorted(Counter(seen.values()).items()),
            }
        )
    return out


def stars(G, p, q, side):
    # Every separating menu covers one side. It is the union of
    # opposite stars (degree >= 2), and singleton vertices each
    # supported by two private edges where necessary.
    D = {}

    def add(H):
        X = sum(1 << (j - 1) for j in {e[side] for e in H})
        bill = sum(G[e][0] for e in H), len(H), tuple(H)
        if X not in D or bill < D[X]:
            D[X] = bill

    for k in range(1, (p, q)[1 - side]):
        incident = [e for e in G if e[1 - side] == k]
        for n in range(2, len(incident) + 1):
            for H in combinations(incident, n):
                add(H)
    for i in range(1, (p, q)[side]):
        incident = [e for e in G if e[side] == i]
        for H in combinations(incident, 2):
            add(H)
    return D


def decision(G, a, b):
    # Both live in the initial yes branch of a test exactly when
    # neither endpoint has appeared before.
    return min((G[v][0], v) for v in G if (v[0] == a) ^ (v[1] == b))


def adaptive(G, p, q):
    edges = list(G)
    masks = [(1 << (a - 1), 1 << (b - 1)) for a, b in edges]
    extra = [decision(G, a, b)[0] for a, b in edges]

    @cache
    def best(U, V):
        if not U or not V:
            return 0, 0, ()
        opt = None
        for j, (u, v) in enumerate(masks):
            if not (U & u or V & v):
                continue
            t, d, w = best(U & ~u, V & ~v)
            both = U & u and V & v
            score = (
                G[edges[j]][0] + max(t, extra[j] if both else 0),
                1 + max(d, int(bool(both))),
                (edges[j], *w),
            )
            opt = min(opt, score) if opt else score
        return opt

    return best((1 << (p - 1)) - 1, (1 << (q - 1)) - 1)


def verify(G, p, q, path):
    L, R = set(range(1, p)), set(range(1, q))
    total = peak = cases = 0
    yes = []
    for j, (a, b) in enumerate(path):
        total += G[a, b][0]
        if a in L and b in R:
            extra, w = decision(G, a, b)
            peak = max(peak, total + extra)
            cases = max(cases, j + 2)
            yes.append(w)
        else:
            yes.append(None)
        L.discard(a)
        R.discard(b)
    assert not L or not R
    return max(peak, total), max(cases, len(path)), yes


def flat(D, k):
    @cache
    def best(U):
        if not U:
            return 0, 0, ()
        bit = U & -U
        opts = []
        for mask, (cost, length, H) in D.items():
            if mask & bit:
                a, b, suffix = best(U & ~mask)
                opts.append((cost + a, length + b, H + suffix))
        return min(opts)

    return best((1 << k) - 1)


def pricing(G, p, q):
    dual = []
    floor = [
        sum(min(c[0] for e, c in G.items() if e[i] == t) for t in range(1, k))
        for i, k in enumerate([p, q])
    ]
    if p == 29:
        # Exact doubled dual weights, obtained by exploratory LP. No
        # optimizer or floating point bounds required for verification.
        dual = [
            12,
            3,
            9,
            4,
            3,
            11,
            4,
            9,
            8,
            11,
            7,
            3,
            8,
            3,
            5,
            8,
            1,
            9,
            9,
            8,
            7,
            4,
            9,
            1,
            4,
            11,
            5,
            12,
        ]
        for mask, (fee, _, _) in stars(G, p, q, 0).items():
            assert sum(v for i, v in enumerate(dual) if mask >> i & 1) <= 2 * fee
        assert sum(dual) == 188 and floor[1] >= 94
        F = [
            (2, 2),
            (8, 2),
            (4, 4),
            (16, 4),
            (28, 4),
            (6, 6),
            (24, 6),
            (7, 9),
            (9, 9),
            (1, 9),
            (3, 26),
            (26, 26),
            (19, 12),
            (12, 12),
            (14, 18),
            (18, 18),
            (15, 19),
            (11, 19),
            (10, 25),
            (17, 25),
            (22, 28),
            (20, 28),
            (5, 31),
            (23, 31),
            (25, 33),
            (13, 33),
            (27, 35),
            (21, 35),
        ]
        fixed = 94
        T = [
            min((G[e][0], e) for e in G if e[0] == i)[1]
            for i in range(1, p)
            if i not in (6, 24)
        ] + [(6, 6), (24, 6)]
        adv = min(floor)
    else:
        fixed, _, F = min(flat(stars(G, p, q, i), k - 1) for i, k in enumerate((p, q)))
        adv, _, T = adaptive(G, p, q)
    L = {tuple(x == a for a, _ in F) for x in range(1, p)}
    R = {tuple(y == b for _, b in F) for y in range(1, q)}
    assert not L & R
    assert sum(G[e][0] for e in F) == fixed and len(F) == p - 1
    price, tests, yes = verify(G, p, q, T)
    assert price == adv and tests == p - 1
    return {
        "fixed": fixed,
        "panel": F,
        "fixed_gates": sum(G[e][1] for e in F),
        "dual": dual,
        "adaptive": adv,
        "negative": T,
        "positive": yes,
        "floors": floor,
    }


def run(times, inputs):
    words = levels(False, 6)[1]
    result = []
    for p, q, b in SETTINGS:
        K = menu(p, q, b, words)
        assert len(words[p - 1]) == b + 1
        H = [e for e, a in K.items() if a[0] < b]
        assert all((u == 1) == (v == 1) for u, v in H)
        result.append(
            {
                "p": p,
                "q": q,
                "peak": b,
                "tests": [[a, b, *z] for (a, b), z in K.items()],
                "words": [words[m] for m in range(1, p)],
                "prices": pricing(K, p, q),
                "checks": [
                    {
                        "grid": size,
                        "layers": [
                            blinded(G, p, q, K, h, words)
                            for h in range(1, 1 + (2 if size == 1225 else 1))
                        ],
                    }
                    for size in {5: (70, 1225), 7: (308,), 29: (1073,)}[p]
                    for G in [Grid(size, 571377 + size)]
                ],
            }
        )
    return result
