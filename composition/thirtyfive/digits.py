"""Binary branch proofs for fixed banks. The verifier uses only integer arithmetic."""

from ..thirtytwo.common import old
from ..twentyeight.common_digits import bits
from .common import get


def system(clauses, groups, limit=19):
    # All rows are >= inequalities. Private arms pay directly.
    cols = sorted(set(i.bit_length() - 1 for c in clauses for i in bits(c)))
    public = [i for i in cols if i < 132]
    local = [[i for i in cols if i // 132 == j + 1] for j in range(6)]
    teams = {}
    for k, g in enumerate(groups):
        for i in sorted({i % 132 for j in g for i in local[j]}):
            teams[k, i] = len(public) + len(teams)
    price = len(public) + len(teams)
    reads = {v: i for i, v in enumerate(public)}
    links = []
    for j in range(6):
        for i in local[j]:
            ids = [teams[k, i % 132] for k, g in enumerate(groups) if j in g]
            if len(ids) == 1:
                reads[i] = ids[0]
            else:
                r = price + len(links)
                reads[i] = r
                links.append((0, ids, [r]))
    A = (
        [(1, [reads[t.bit_length() - 1] for t in bits(c)], []) for c in clauses]
        + links
        + [(-limit, [], [reads[i] for i in public + r]) for r in local]
    )
    return price, price + len(links), A


def cut(problem):
    import highspy as hi
    import numpy as np

    price, n, A = problem
    h = hi.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("threads", 1)
    h.setOptionValue("presolve", "off")
    h.addVars(n, np.zeros(n), np.ones(n))
    h.changeColsCost(price, np.arange(price), np.ones(price))
    M = []
    cuts = []

    def add(b, c):
        ids = np.nonzero(c)[0]
        M.append(np.r_[c, -b])
        assert (
            h.addRow(int(b), hi.kHighsInf, len(ids), ids, c[ids]) == hi.HighsStatus.kOk
        )

    for b, x, y in A:
        c = np.zeros(n, dtype=int)
        c[x] = 1
        c[y] = -1
        add(b, c)
    for it in range(25):
        h.run()
        if h.getObjectiveValue() > 85:
            break
        s = h.getSolution()
        vals = np.r_[s.col_value, 1]
        B = np.array(M)
        candidates = {}
        for i, j in enumerate(h.getBasicVariables()[1]):
            if j < 0 or abs(vals[j] - round(vals[j])) < 1e-5:
                continue
            u = h.getBasisInverseRow(i)[1]
            for d in [2, 3, 6, 12]:
                w = np.rint(u * d).astype(int)
                ix = np.nonzero(w)[0]
                g = w[ix] @ B[ix]
                upper = np.nonzero((vals[:-1] > 0.5) & (g[:-1] % d != 0))[0]
                g[-1] += g[upper].sum()
                g[upper] *= -1
                r = -g[-1] % d
                if not r:
                    continue

                def f(t):
                    return np.minimum(t % d * (d - r), (-t) % d * r)

                row = f(-w[ix]) @ B[ix]
                row[-1] -= r * (d - r)
                v = f(g[:-1])
                row[-1] += v[upper].sum()
                v[upper] *= -1
                row[:-1] += v
                if not row.any():
                    continue
                row //= np.gcd.reduce(row)
                v = -row @ vals
                if v > 1e-6 and np.max(np.abs(row)) <= 128:
                    candidates[row.tobytes()] = (
                        v / np.linalg.norm(row),
                        row,
                        [d, [[int(i), int(w[i])] for i in ix], list(map(int, upper))],
                    )
        if not candidates:
            break
        for _, q, cert in sorted(candidates.values(), key=lambda z: -z[0])[:52]:
            add(-q[-1], q[:-1])
            cuts.append(cert)
    return cuts


def extend(problem, cuts):
    from math import gcd

    price, n, A = problem
    A = A.copy()
    for d, weights, upper in cuts:
        g = [0] * (n + 1)
        assert d >= 2 and all(0 <= i < len(A) for i, w in weights)

        def add(g, i, w):
            b, x, y = A[i]
            for j in x:
                g[j] += w
            for j in y:
                g[j] -= w
            g[-1] -= b * w

        for i, w in weights:
            add(g, i, w)
        for j in upper:
            g[-1] += g[j]
            g[j] *= -1
        r = -g[-1] % d

        def fee(t):
            return min(t % d * (d - r), (-t) % d * r)

        c = [fee(t) for t in g[:-1]] + [-r * (d - r)]
        for j in upper:
            c[-1] += c[j]
            c[j] *= -1
        for i, w in weights:
            add(c, i, fee(-w))
        z = gcd(*c)
        A.append(
            (
                -c[-1] // z,
                [i for i, t in enumerate(c[:-1]) for _ in range(t // z)],
                [i for i, t in enumerate(c[:-1]) for _ in range(-t // z)],
            )
        )
    return price, n, A


def search(problem, cap, stop=50000, *, witness=None):
    import highspy as hi
    import numpy as np

    price, n, A = problem
    h = hi.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("threads", 1)
    h.setOptionValue("presolve", "off")
    h.addVars(n, np.zeros(n), np.ones(n))
    h.changeColsCost(price, np.arange(price), np.ones(price))
    for b, x, y in A:
        from collections import Counter

        u = Counter(x)
        u.subtract(y)
        status = h.addRow(b, hi.kHighsInf, len(u), list(u), list(u.values()))
        assert status == hi.HighsStatus.kOk
    leaves = []
    branches = 0

    def visit():
        nonlocal branches
        if branches >= stop:
            return None
        branches += 1
        h.run()
        if h.getModelStatus() == hi.HighsModelStatus.kInfeasible:
            _, ok, dual = h.getDualRay()
            assert ok
        else:
            assert h.getModelStatus() == hi.HighsModelStatus.kOptimal
            s = h.getSolution()
            if h.getObjectiveValue() <= cap + 1e-6:
                q, i = max((min(x, 1 - x), i) for i, x in enumerate(s.col_value))
                if q < 1e-6:
                    if witness is not None:
                        witness.extend(j for j, x in enumerate(s.col_value) if x > 0.5)
                    raise ValueError(("feasible", h.getObjectiveValue()))
                candidates = sorted(
                    (
                        (min(x, 1 - x), -i)
                        for i, x in enumerate(s.col_value)
                        if 1e-6 < x < 1 - 1e-6
                    ),
                    reverse=True,
                )

                def test(i):
                    fees = []
                    for v in [0, 1]:
                        h.changeColBounds(i, v, v)
                        h.run()
                        fees.append(
                            min(cap + 1, h.getObjectiveValue())
                            if h.getModelStatus() == hi.HighsModelStatus.kOptimal
                            else cap + 1
                        )
                        h.changeColBounds(i, 0, 1)
                    return min(fees) * 3 + max(fees)

                i = max([-j for _, j in candidates[:10]], key=test)
                children = []
                for v in [0, 1]:
                    h.changeColBounds(i, v, v)
                    children.append(visit())
                    h.changeColBounds(i, 0, 1)
                    if children[-1] is None:
                        return None
                return [i, *children]
            dual = s.row_dual
        from fractions import Fraction
        from math import lcm

        vals = [
            (i, Fraction(float(v)).limit_denominator(10000))
            for i, v in enumerate(dual)
            if v > 1e-9
        ]
        scale = lcm(*(x.denominator for i, x in vals))
        leaves.append([scale, [(i, int(q * scale)) for i, q in vals]])
        return len(leaves) - 1

    tree = visit()
    return dict(tree=tree, leaves=leaves if tree is not None else [], nodes=branches)


def check(problem, proof, cap):
    price, n, A = problem
    used = set()

    def visit(t, fixed):
        if isinstance(t, int):
            scale, q = proof["leaves"][t]
            assert scale > 0
            c = [scale] * price + [0] * (n - price)
            budget = 0
            for i, z in q:
                assert z > 0 and 0 <= i < len(A)
                used.add(i)
                b, x, y = A[i]
                budget += z * b
                for j in x:
                    c[j] -= z
                for j in y:
                    c[j] += z
            val = budget + sum(
                v * fixed[i] if i in fixed else min(0, v) for i, v in enumerate(c)
            )
            assert val > cap * scale, (val, scale)
            return
        i, a, b = t
        assert 0 <= i < n and i not in fixed
        visit(a, {**fixed, i: 0})
        visit(b, {**fixed, i: 1})

    visit(proof["tree"], {})
    return sorted(used)


def shrink(problem, count):
    import highspy as hi
    import numpy as np

    price, n, A = problem
    h = hi.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("threads", 1)
    h.addVars(n, np.zeros(n), np.ones(n))
    h.changeColsIntegrality(n, np.arange(n), np.ones(n, dtype=np.uint8))
    for b, x, y in A + [(-85, [], list(range(price)))]:
        assert (
            h.addRow(
                b, hi.kHighsInf, len(x + y), x + y, [1.0] * len(x) + [-1.0] * len(y)
            )
            == hi.HighsStatus.kOk
        )
    core = {}
    for i in sorted(range(count), key=lambda j: -len(A[j][1])):
        h.changeRowBounds(i, 0, hi.kHighsInf)
        h.run()
        if h.getModelStatus() == hi.HighsModelStatus.kInfeasible:
            continue
        assert h.getModelStatus() == hi.HighsModelStatus.kOptimal
        core[i] = [j for j, x in enumerate(h.getSolution().col_value) if x > 0.5]
        h.changeRowBounds(i, 1, hi.kHighsInf)
    return list(core.items())


def prove(problem):
    cuts = cut(problem)
    ext = extend(problem, cuts)
    proof = search(ext, 85, 2000)
    assert proof["tree"] is not None
    ids = set(check(ext, proof, 85))
    for k in reversed(range(len(cuts))):
        if len(problem[-1]) + k in ids:
            ids.update(i for i, w in cuts[k][1])
    return dict(cuts=cuts, proof=proof, used=sorted(ids))


def core_problem(problem, ids, count):
    price, n, A = problem
    return price, n, [A[i] for i in ids] + A[count:]


def audit(problem, core, count):
    price, n, A = problem
    for i, w in core:
        take = set(w)
        assert len({j for j in w if j < price}) <= 85 and all(0 <= j < n for j in take)
        for k in [j for j, _ in core] + list(range(count, len(A))):
            b, x, y = A[k]
            assert (len(take.intersection(x)) - len(take.intersection(y)) >= b) == (
                k != i
            )
    return core_problem(problem, [i for i, w in core], count)


def certify(q, t):
    clauses = q["separate"][0]
    p = system(clauses, t["rows"][360][0])
    result = prove(p)
    ids = [i for i in result["used"] if i < len(clauses)]
    core = [
        [ids[i], w] for i, w in shrink(core_problem(p, ids, len(clauses)), len(ids))
    ]
    return dict(
        initial=len(ids), core=core, certificate=prove(audit(p, core, len(clauses)))
    )


def reprice(t):
    prices = []
    gaps = []
    for j, (groups, flag, rows) in enumerate(t["rows"]):
        q = [min(r[1] for r in rows[1:] if r[0] <= limit) for limit in range(18, 27)]
        prices.append(q)
        if flag:
            gaps.extend(
                [j - 1, i + 18, v, w]
                for i, (v, w) in enumerate(zip(prices[-2], q))
                if v != w
            )
    fronts = []
    for size, flag, floor, oldfront in t["fronts"]:
        menu = [
            q
            for i, q in enumerate(prices)
            if (i >= 360) == (size == 3) and i % 2 == flag
        ]
        front = []
        for i, v in enumerate(map(min, zip(*menu))):
            if not front or front[-1][1] != v:
                front.append([18 + i, v])
        assert front == [r[:2] for r in oldfront]
        fronts.append(front)
    return dict(fronts=fronts, gaps=gaps)


def run(times, inputs):
    return [
        dict(**reprice(t), **certify(q, t))
        for q, t in zip(old("digits"), get("digits"), strict=True)
    ]
