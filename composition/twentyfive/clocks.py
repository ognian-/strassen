"""A marked clock, reciprocal assisting maps and positive product ambiguities."""

import json
from itertools import combinations, combinations_with_replacement
from time import perf_counter
from ..twentyfour import clocks as old
from ..twentyfour.clocks import S
from .recovery import choices, canonical, prices


def multiply(u, v):
    return [u[0] * v[0] // S, u[1] * v[1] // S + 1]


def marks(panel):
    return [int([1, 1] in chart[3][0][0]) for chart in panel["charts"]]


def centres(obs, bits, on):
    return [r + ([[S * (1 + b)] * 2] if on else []) for r, b in zip(obs, bits)]


def spreads(obs, bits):
    rows = []
    for mask in range(1, 64):
        ids = choices(mask)
        active = {tuple(tuple(v) for v in obs[j]) for j in ids}
        labels = {bits[i] for i in ids}
        r = old.radius(sorted(active))
        assert not len(active) > 1 or r[0] > 0
        causes = []
        if len(active) > 1:
            causes.append("histogram")
        if len(labels) > 1:
            causes.append("orientation")
        common = prices(canonical(mask))
        for mode, tag in enumerate(("sep", "fused")):
            for b in range(4):
                individ = {prices(canonical(1 << i))[mode][b] for i in ids}
                if len(individ) > 1:
                    causes.append(f"price/{tag}/{b}")
                if common[mode][b] > max(individ):
                    causes.append(f"map/{tag}/{b}")
        unit = [max(v, S // 2) if len(labels) > 1 else v for v in r]
        rows.append([mask, r, unit, common, causes])
    # Each event threshold is the lower envelope of a fixed term and
    # max(raw,g/2). Store the two best raw intervals and all attaining masks.
    first = {}
    for cause in sorted({s for row in rows for s in row[-1]}):
        groups = []
        for flag in (False, True):
            subset = [
                (i, r)
                for i, r, u, c, causes in rows
                if cause in causes and ("orientation" in causes) == flag
            ]
            if not subset:
                groups.append(None)
                continue
            bound = [min(r[t] for i, r in subset) for t in (0, 1)]
            contenders = [i for i, r in subset if r[0] <= bound[1]]
            groups.append([bound, contenders])
        first[cause] = groups
    return rows, first


def products(obs):
    keys = list(combinations_with_replacement(range(len(obs)), 2))
    data = [[multiply(a, b) for a, b in zip(obs[i], obs[j])] for i, j in keys]
    return keys, data


def cert(mat, rows, cols):
    m = [[mat[i][j] for j in cols] for i in rows]
    det = old.determinant(m)
    assert det[0] * det[1] > 0
    return [list(rows), cols, det]


def erase(matrix, product, on):
    # Sparse factors for the reciprocal, unit target and assistance.
    # A nonzero in L references an exact reciprocal entry. M is integral
    # after multiplying by two. Zeros on both maps are implicit.
    m, n = len(matrix), len(matrix[0])
    if product:
        r = m
        L = [[i, i, None] for i in range(m)]
        M = [[j, i, [i, j]] for i in range(m) for j in range(n)]
    else:
        r = 4 + on
        L = [[i, j, [i, k]] for i in range(m) for j, k in enumerate((0, 1, 4, 5))]
        M = [[j, t, None] for j, t in enumerate((0, 1, 0, 1, 2, 3))]
        if on:
            L.append([m - 1, 4, None])
            M.extend([[j, 4, "half"] for j in (2, 3)])
    # Rational multipliers and exact inverse references. Reduce all
    # nonzero products by collecting references to equal entries.
    total = 0
    for i, row in enumerate(matrix):
        for j, d in enumerate(row):
            a = [(u, v) for k, u, v in L if k == i]
            b = [(u, v) for k, u, v in M if k == j]
            terms = 0
            for u, x in a:
                for v, y in b:
                    if u != v:
                        continue
                    total += 1
                    if y == "half":
                        assert x is None and d == [S, S]
                        terms += 1
                    else:
                        t = x if x is not None else y
                        assert t is not None
                        other = matrix[t[0]][t[1]]
                        if other == d:
                            terms += 2
                        else:
                            assert d == [S, S] and other == [2 * S, 2 * S]
                            terms += 1
            assert terms == 2
    return dict(
        shape=[m, n],
        wire=r,
        L=L,
        M=M,
        contractions=total,
        support=[m, len(L), n, len(M)],
    )


def ranks(obs, bits, on):
    cols = centres(obs, bits, on)
    words, data = products(cols)
    rows = []
    for isprod, tab in enumerate((cols, data)):
        a = list(zip(*tab))
        for inv, t in enumerate((a, old.reciprocal(a))):
            if isprod:
                k = 7 if inv else 6
                pairs = list(combinations_with_replacement((0, 1, 4, 5), 2))
                ids = list(range(7)) if inv else [0, 1, 2, 4, 5, 7]
                chosen = [words.index(pairs[j]) for j in ids]
                extra = words.index((0, 2))
            else:
                k = 4 if inv else 3
                chosen = [0, 1, 4, 5][:k]
                extra = 2
            ri = list(range(k))
            if on:
                chosen.append(extra)
                ri.append(7)
            rows.append(cert(t, ri, chosen))
    return dict(
        ranks=[len(r[0]) for r in rows],
        minors=rows,
        words=words,
        maps=[erase(list(zip(*tab)), i, on) for i, tab in enumerate((cols, data))],
    )


def add(u, v):
    return [u[0] + v[0], u[1] + v[1]]


def mul(u, n):
    return sorted([n * x for x in u])


def discrim(e, f, g):
    def times(a, b):
        q = [x * y for x in a for y in b]
        return [min(q), max(q)]

    return add(times(f, f), mul(times(e, g), -4))


def compressed(obs):
    # At five channels choose P=x+(y+z)/100. Substituting x=P-(y+z)/100
    # makes the binary tail coefficients 10000 times the original scale.
    _, a = products([obs[j] for j in (0, 1, 4)])
    m = list(zip(*a))
    six = [cert(m, ids, list(range(6))) for ids in combinations(range(7), 6)]
    five = []
    for ids in combinations(range(7), 5):
        q = []
        for skip in range(6):
            sub = [
                [r[j] for j in range(6) if j != skip]
                for i, r in enumerate(m)
                if i in ids
            ]
            q.append(mul(old.determinant(sub), (-1) ** skip))
        a, b, d, e, f, g = q
        E = add(a, add(mul(b, -100), mul(e, 10000)))
        F = add(mul(a, 2), add(mul(add(b, d), -100), mul(f, 10000)))
        G = add(a, add(mul(d, -100), mul(g, 10000)))
        D = discrim(E, F, G)
        assert E[0] * E[1] > 0 and D[0] > 0
        five.append([ids, q, E, F, G, D])
    return dict(six=six, five=five)


def run(times, inputs):
    panel = json.loads((inputs / "recovery.json").read_text())
    prev = json.loads((old.ARCHIVE / "clocks.json").read_text())
    model = prev["models"][0]
    K = model["K"]
    table = {tuple(q["shape"]): q for q in panel["blocks"]}
    for shape, r in table.items():
        assert r["prices"] == prices(shape)
    obs = [old.measure(K, table[canonical(1 << i)]["hist"]) for i in range(6)]
    bits = marks(panel)
    assert bits == [1, 1, 0, 0, 1, 1]
    assert obs[0] == obs[2] and obs[1] == obs[3]
    for i in range(6):
        h = table[canonical(1 << i)]["hist"]
        assert sum(a * (-1) ** k * 2 ** (3 - k) for k, a in enumerate(h)) == 0
    rows, first = spreads(obs, bits)
    t = perf_counter()
    maps = [ranks(obs, bits, on) for on in (0, 1)]
    times["ranks"] = perf_counter() - t
    t = perf_counter()
    product = compressed(obs)
    times["incidence"] = perf_counter() - t
    return dict(
        times=model["times"],
        K=K,
        scale=S,
        bits=bits,
        observations=obs,
        events=rows,
        first=first,
        rank=maps,
        compressed=product,
        controls=old.controls(),
        kernel=[old.minor(t, 7) for t in (K, old.reciprocal(K))],
        tails=old.backtest(prev),
    )
