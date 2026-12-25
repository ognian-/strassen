"""The complete dispatch optimum and what a common repair must remember."""

from collections import Counter
from itertools import product
from math import comb, prod

from ..thirtyfour.fold import replay, triple
from ._installs import PAIR, physical, scenarios
from .common import old, past


def cube(data):
    result = []

    def inspect(s, selected, I, R):
        assert s.solve()
        model = set(s.get_model())
        chosen = sorted(k for k, v in selected.items() if v in model)
        literals = [selected[k] for k in chosen]
        # Exclude every other choice, including changes on several arms.
        for v in literals:
            assert not s.solve(assumptions=[-v])
        flex = []
        fixed = []
        for (t, i, j), v in sorted(I.items()):
            if (t, data[t][4][i][j]) in chosen:
                if s.solve(assumptions=[-v]):
                    flex.append((t, i, j))
                else:
                    fixed.append((t, i, j))
        assert len(fixed) == 40 and len(flex) == 20
        assert s.solve(assumptions=[I[v] for v in flex])
        assert s.solve(assumptions=[-I[v] for v in flex])
        result.extend([chosen, fixed, flex, len(selected), len(I), len(R)])

    stub = [[t, [], []] for t in data]
    physical(
        {},
        None,
        installs=stub,
        seal_prefix=0,
        deviation=set(),
        inspect_solutions=inspect,
    )

    def lower(s, selected, I, R):
        assert not s.solve()

    physical(
        {},
        None,
        installs=stub,
        seal_prefix=0,
        deviation=set(),
        inspect_solutions=lower,
        state_limit=1009,
    )
    return result


def make(data, K, F):
    X = []
    for t, (x, _, n, G, H, k) in data.items():
        parts = [j for a, j in K if a == t]
        g = [row[:] for row in G]
        h = [row[:] for row in H]
        for j in parts:
            g.append(g[j][1:])
            g[j] = g[j][:1]
        for a, i, j in F:
            if a == t:
                h[i][j] = n + parts.index(h[i][j])
        h.extend(h[i][:] for i in parts)
        replay(x, t, g, h)
        X.append([x, t, len(g), g, h, None])
    return X


def verify_cube(K, F, E, data):
    for x, t, n, G, H, k in data.values():
        assert sorted(y for row in G for y in row) == list(range(512))
        replay(x, t, G, H)
    size, L, _ = triple(make(data, K, F))
    c, L1, _ = triple(make(data, K, F + E))
    assert size == c == 1010 and L == L1
    counts = Counter(L.values())
    assert all((t, i) not in K and counts[L[t, i]] == 1 for t, i, j in E)
    return sorted(Counter(counts.values()).items())


def menu(targets, n):
    # One common target for each received message. Minimize the number
    # of messages covering all sources under a bound on worst charge.
    out = []
    prev = n + 1
    for d in range(1 + max(max(cost) for w, cost, names in targets)):
        choices = {}
        for w, price, _ in targets:
            mask = sum(1 << j for j, x in enumerate(price) if x <= d)
            if mask:
                choices.setdefault(mask, w)
        U = {0: ()}
        for z, w in choices.items():
            for oldset, R in list(U.items()):
                J = oldset | z
                if J not in U or len(U[J]) > len(R) + 1:
                    U[J] = (*R, w)
        if (A := U.get((1 << n) - 1)) and len(A) < prev:
            out.append((d, len(A), A))
            prev = len(A)
            if prev == 1:
                break
    return out


def targets(K, F, E, full):
    out = []
    rows = []
    for index, H in enumerate(scenarios()):
        tags = [t for t, V, R in H]
        if any((t, k) not in K for t, V, R in H for k in V):
            continue
        I = {(t, i, j) for t, V, R in H for i, j in R}
        assert I <= set(F + E)

        def seen(x, tags=tags):
            return x[0] in tags and (full or x[1] < 246)

        R = set(filter(seen, F)) - I
        v = sum(1 << j for j, x in enumerate(E) if seen(x))
        h = sum(1 << j for j, x in enumerate(E) if seen(x) and x in I)
        rows.append((index, len(R), v, h))
        out.append(R)
    compulsory = set.union(*out)
    varying = []
    groups = {}
    for j in range(len(E)):
        col = tuple(
            int(bool(h >> j & 1)) if v >> j & 1 else None for i, m, v, h in rows
        )
        groups.setdefault(col, []).append(j)
        if {0, 1} <= set(col):
            varying.append(E[j])
    assert not compulsory & set(varying)
    options = []
    for vals in product(*(range(1 + len(J)) for J in groups.values())):
        w = sum(1 << i for J, k in zip(groups.values(), vals) for i in J[:k])
        price = [m + ((w ^ h) & v).bit_count() for i, m, v, h in rows]
        options.append((w, price, vals))
    regrets = [(w, [z - r[1] for z, r in zip(P, rows)], V) for w, P, V in options]
    return {
        "full": full,
        "rows": rows,
        "required": sorted(compulsory),
        "varying": varying,
        "distinct": len(options),
        "mass": sum(
            prod(comb(len(G), k) for G, k in zip(groups.values(), V))
            for w, C, V in options
        ),
        "absolute": menu(options, len(rows)),
        "excess": menu(regrets, len(rows)),
    }


def run(times, inputs):
    data = {
        t: row for row in past(32, "fold")["literal"] if (t := row[1]) in [4, 16, 64]
    }
    K, F, E, *size = cube(data)
    levels = verify_cube(K, F, E, data)

    def block(k):
        return sorted(v for v in F if v[0] == 4 and data[4][4][v[1]][v[2]] == k)

    L, R = block(243), block(319)
    assert len(L) == len(R) == 10 and tuple(L[-2:]) == PAIR
    bounds = [(k, 2 * k, 1 + max(L[k - 1][1], R[k - 1][1])) for k in range(1, 11)]
    for tags, change, H, n, h, _, _, _ in old("dispatch"):
        assert h == {None: 244, 64: 244, 4: None, 16: 0}[change]
    return {
        "splits": K,
        "mandatory": F,
        "optional": E,
        "sizes": size,
        "classes": levels,
        "advice": [targets(K, F, E, f) for f in (False, True)],
        "blind": bounds,
    }
