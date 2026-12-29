"""Exact budgets for positive sums of thin four-terminal crossing networks."""

from collections import Counter, defaultdict
from itertools import product
from math import isqrt

# Each of the two opposite copy requests may spend bits on these paths.
# A letter is a physical site. The common coefficient label has no internal edge.
PATHS = ("ac", "bd", "abc", "adc", "bad", "bcd", "a-c", "b-d")
EDGES = ("ab", "bc", "cd", "ad", "ac", "bd")


def costs(k, b):
    if not 0 <= b <= k or k < 1:
        raise ValueError((k, b))
    # Minimum log budget on the number of terms.
    return max(0, k + (k % 2) - 4 * b, int(k == 4 * b and b % 2 == 1))


def rank_bound(k, b):
    return isqrt(1 << (k + 2 * b)) ** 2 * (1 << (2 * b))


def schedule(k, b):
    c = costs(k, b)
    # Choose the numbers of common bits assigned to the two demands before
    # optimizing construction costs. The two sides of each request split as
    # evenly as possible. At equality the two residual counts must be even.
    z = k - b
    i = min(c, z)
    if c + 4 * b == k and (z - i) % 2:
        i -= 1
    j = c - i
    assert min(i, j) >= 0 and max(i, j) <= z
    x, y = z - i, z - j
    return b, b, (x + 1) // 2, x // 2, (y + 1) // 2, y // 2, i, j


def widths(split):
    v = Counter()
    for path, bits in zip(PATHS, split, strict=True):
        if "-" in path:
            continue
        for g in range(len(path) - 1):
            v["".join(sorted(path[g : g + 2]))] += bits
    return [v[t] for t in EDGES]


def prices(k, b):
    split = schedule(k, b)
    c = sum(split[-2:])
    ab, bc, cd, da, ac, bd = widths(split)
    theta_num = max(0, ab - b, cd - b)
    assert 0 <= theta_num <= k
    assert max(bc, da) <= k - theta_num + b and max(ac, bd) <= b
    assert split[0] + split[2] + split[3] + split[6] == k
    assert split[1] + split[4] + split[5] + split[7] == k
    D = 1 << (2 * k)
    r = rank_bound(k, b)
    if c and r * (1 << (c - 1)) >= D:
        assert k == 4 * b and b % 2 and c == 1
    assert r * (1 << c) >= D
    return [k, b, c, theta_num, split, widths(split)]


def axes(split):
    # For each source coordinate, name exactly one or two of the six edge
    # variables, or one term-label bit. Record independent variables by site.
    sizes = Counter()
    slots = Counter()
    conditions = defaultdict(list)
    for path, bits in zip(PATHS, split, strict=True):
        pair = path[0] + path[-1]
        for _ in range(bits):
            links = (
                ["menu"]
                if "-" in path
                else ["".join(sorted(path[r : r + 2])) for r in range(len(path) - 1)]
            )
            names = []
            for e in links:
                names.append((e, sizes[e]))
                sizes[e] += 1
            for site, variable in [(path[0], names[0]), (path[-1], names[-1])]:
                conditions[site].append(((site, slots[pair]), variable))
            if len(names) == 2:
                conditions[path[1]].append(tuple(names))
            slots[pair] += 1
    assert [sizes[e] for e in EDGES] == widths(split)
    assert sizes["menu"] == sum(split[-2:])
    assert slots["ac"] == slots["bd"]
    # Every external occurrence may be read only at its site. Each edge bit
    # must occur at just its two endpoints. Check the connected components.
    adj = defaultdict(list)
    for site, tests in conditions.items():
        for u, v in tests:
            assert all(p == "menu" or site in p for p, _ in [u, v])
            adj[u].append(v)
            adj[v].append(u)
    remaining = set(adj)
    destinations = []
    while remaining:
        a = min(remaining)
        parts = {a}
        pending = [a]
        for u in pending:
            for v in adj[u]:
                if v not in parts:
                    pending.append(v)
                    parts.add(v)
        ext = sorted((p, i) for p, i in pending if len(p) == 1)
        assert len(ext) == 2 and ext[0][1] == ext[1][1]
        assert all(len(adj[u]) == (1 if len(u[0]) == 1 else 2) for u in pending)
        destinations.append((ext[0][0] + ext[1][0], ext[0][1]))
        remaining -= parts
    assert sorted(destinations) == list(product(["ac", "bd"], range(slots["ac"])))
    return sizes, conditions


def evaluate(k, b):
    # Explicitly contract the four independent, local Boolean tables.
    # No use of the desired output tensor in generating or applying a gate.
    split = schedule(k, b)
    sizes, conditions = axes(split)

    def table(site):
        incoming = ["menu", *[e for e in EDGES if site in e]]
        rows = {}
        for digits in product(*(range(1 << sizes[e]) for e in incoming)):
            register = dict(zip(incoming, digits, strict=True))

            def val(z, reg=register):
                return (reg[z[0]] >> z[1]) & 1

            v = sum(val(w) << u[1] for u, w in conditions[site] if u[0] == site)
            register[site] = v
            if all(val(u) == val(w) for u, w in conditions[site]):
                rows[digits] = v
        return incoming, rows

    # Join tables on already assigned edge values and the term number.
    bank = [({}, ())]
    bound = set()
    work = []
    for site in "abcd":
        names, rows = table(site)
        keys = [i for i in names if i in bound]
        nxt = defaultdict(list)
        for t, v in rows.items():
            z = dict(zip(names, t, strict=True))
            nxt[tuple(z[i] for i in keys)].append((z, v))
        bank = [
            (z | u, t + (v,))
            for z, t in bank
            for u, v in nxt[tuple(z[i] for i in keys)]
        ]
        work.append([len(rows), len(bank)])
        bound.update(names)
    ans = Counter(t for _, t in bank)
    accepted = Counter(z["menu"] for z, _ in bank)
    assert ans == Counter((a, b0, a, b0) for a, b0 in product(range(1 << k), repeat=2))
    assert len(accepted) == 1 << sizes["menu"] and len(set(accepted.values())) == 1
    return [k, b, work, len(ans), len(accepted), min(accepted.values())]


def signed():
    # k=1, b=0. U uses ab and cd. V uses ad and bc. The empty
    # information on remaining edges is a single value at each endpoint.
    r = []
    for a, b, c, d in product([0, 1], repeat=4):
        pos = int((a, b) == (0, 1) and (c, d) == (0, 1))
        neg = int((a, b) == (1, 0) and (c, d) == (1, 0))
        off = int(a != b and c != d)
        u = 2 * (pos + neg) - off
        v = int(a == d and b == c)
        assert u == (b - a) * (d - c)
        assert u + v == int(a == c and b == d)
        r.append([a, b, c, d, pos, neg, off, u, v])
    norm = [sum(x[j] ** 2 for x in r) for j in (-2, -1)]
    dot = sum(x[-2] * x[-1] for x in r)
    assert norm == [4, 4] and dot == -2
    return {"terms": r, "squares": norm, "dot": dot}


def run():
    controls = []
    for k in range(1, 129):
        for b in range(k + 1):
            row = prices(k, b)
            if k <= 16 or b in (k // 5, k // 4) and k <= 40:
                axes(row[4])
        menu = next(b for b in range(k + 1) if costs(k, b) <= b)
        single = next(b for b in range(k + 1) if not costs(k, b))
        assert menu == (k + (k % 2) + 4) // 5
        assert single == (k + 3) // 4 + int(k % 8 == 4)
        if k <= 40 or k in (64, 96, 128):
            controls.append([k, menu, single])
    budgets = [[k, b] for k in range(1, 5) for b in range(k + 1)] + [
        [5, 1],
        [6, 1],
        [7, 2],
        [8, 2],
    ]
    return {
        "prices": controls,
        "contractions": [evaluate(k, b) for k, b in budgets],
        "examples": [
            prices(k, b)
            for k, b in [(4, 1), (5, 1), (7, 2), (8, 1), (10, 2), (20, 4), (64, 13)]
        ],
        "signed": signed(),
    }
