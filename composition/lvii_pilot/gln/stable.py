"""Close a lattice under the two filtered Frobenius operations.

The test is over O = Z_p[pi] with pi^16=p. Columns are triangular in the
quotient by K first, then in K. The diagonal is always a uniformizer power.
"""

from . import strong as s
from .ramified import Truncation

PIVOTS = (0, 1, 2, 3, 8)
REST = tuple(j for j in range(len(s.Z)) if j not in PIVOTS)
CUT = len(REST)
N = len(s.Z)
assert tuple(s.Z[i] for i in PIVOTS) == tuple(
    tuple(int(i == j) for j in range(N - CUT)) for i in range(N - CUT)
)


class Closure:
    def __init__(self, spec, p=101, h=128):
        assert len(spec) == N
        self.spec = spec
        self.h = h
        self.r = r = Truncation(p, 16, h + 18)
        self.zero = r.zero
        self.values = [r.term(v, u) for v, u in spec]
        assert sum(r.order(a) for a in self.values) == 16 * (N - CUT)
        self.d = [h] * N
        self.cols = [
            [r.term(h) if i == j else r.zero for i in range(N)] for j in range(N)
        ]
        self.dirty = set(range(CUT, N))
        self.steps = self.changes = 0

    def change(self, x, *, out):
        """out maps adapted coordinates to eigenline coordinates."""
        r = self.r
        y = [r.zero] * N
        c = x[CUT:] if out else [x[i] for i in PIVOTS]
        if out:
            for i, v in zip(PIVOTS, c, strict=True):
                y[i] = v
        else:
            y[CUT:] = c
        for j, i in enumerate(REST):
            v = x[j if out else i]
            for z, k in zip(c, s.Z[i], strict=True):
                if z != r.zero and k:
                    v = r.sub(v, z if k == (-1 if out else 1) else r.sub(r.zero, z))
            y[i if out else j] = v
        return y

    def operation(self, j):
        """The two operations on the basis adapted to the filtration."""
        r = self.r
        x = self.change(self.cols[j], out=True)
        y = [r.mul(a, b) for a, b in zip(self.values, x, strict=True)]
        if j >= CUT:
            if min(map(r.order, y)) < r.e:
                raise ArithmeticError("rescale the initial lattice")
            y = [r.down(z, r.e) for z in y]
        return self.change(y, out=False)

    def reciprocal(self, a):
        r = self.r
        u = r.term(0, pow(a[0], -1, r.p))
        t = 1
        while t < r.precision:
            u = r.mul(u, r.sub(r.term(0, 2), r.mul(a, u)))
            t *= 2
        assert r.mul(a, u) == r.term(0)
        return u

    def reduce(self, x, *, enlarge=False):
        """Return coordinates, or update the lattice by adjoining x."""
        r = self.r
        co = [r.zero] * N
        for j in range(N):
            if x[j] == r.zero:
                continue
            d = r.order(x[j])
            if d < self.d[j]:
                if not enlarge:
                    return None
                u = self.reciprocal(r.down(x[j], d))
                self.cols[j], x = [r.mul(u, v) for v in x], self.cols[j]
                assert self.cols[j][j] == r.term(d)
                self.d[j] = d
                self.dirty.add(j)
                self.changes += 1
            g = r.down(x[j], self.d[j])
            co[j] = g
            x[j] = r.zero
            for i in range(j + 1, N):
                if self.cols[j][i] != r.zero:
                    x[i] = r.sub(x[i], r.mul(g, self.cols[j][i]))
        return co

    def close(self):
        while self.dirty:
            j = min(self.dirty)
            self.dirty.remove(j)
            self.steps += 1
            self.reduce(self.operation(j), enlarge=True)
        return self

    def certify(self):
        """Check the final inclusions, and return Frobenius in the residue basis."""
        r = self.r
        for i, col in enumerate(self.cols):
            assert all(x == r.zero for x in col[:i]) and col[i] == r.term(self.d[i])
            assert (
                self.reduce([r.term(self.h) if k == i else r.zero for k in range(N)])
                is not None
            )
        a = []
        for j in range(N):
            x = self.reduce(self.operation(j))
            assert x is not None
            a.append([v[0] % r.p for v in x])
        # Each column of a represents one of F, F/p in the adapted basis.
        assert len(span(a, r.p)) == N
        return list(map(list, zip(*a, strict=True)))

    def profile(self):
        r = self.r
        rows = list(zip(*(self.change(x, out=True) for x in self.cols), strict=True))
        g = [min(map(r.order, row)) for row in rows]
        # Use the displayed eigenline coefficients themselves as lifts.
        # All ambiguities are already inside pi times the lattice.
        R = Truncation(r.p, r.e, self.h + 1)
        vals = R.smith(
            [[r.down(x, z) for x in row] for row, z in zip(rows, g, strict=True)]
        )
        assert vals[-1] <= self.h
        assert sum(vals) == sum(self.d) - sum(g)
        return {
            "length": sum(vals),
            "depth": vals[-1],
            "exponents": vals,
            "projection_powers": [v - self.h for v in g],
        }

    def gauges(self):
        r = self.r
        return [
            min(map(r.order, row)) - self.h
            for row in zip(*(self.change(x, out=True) for x in self.cols), strict=True)
        ]

    def length(self):
        return sum(self.d) - self.h * N - sum(self.gauges())

    def individual(self):
        """Price and primitive vector of each coordinate in M modulo pi."""
        r = self.r
        old = self.r
        self.r = Truncation(r.p, r.e, 2 * self.h + 18)
        try:
            a = []
            for j in range(N):
                v = [r.term(self.h) if i == j else r.zero for i in range(N)]
                coeffs = self.reduce(self.change(v, out=False))
                h = min(map(self.r.order, coeffs))
                assert h <= self.h
                a.append((-h, tuple(self.r.down(x, h)[0] % r.p for x in coeffs)))
        finally:
            self.r = old
        price = [z - g for (z, _), g in zip(a, self.gauges(), strict=True)]
        assert all(t >= 0 for t in price)
        return price, [row for _, row in a]

    def adjoin(self, shifts):
        """Adjoin a coordinate lattice, enlarging the current closed one."""
        r = self.r
        assert len(shifts) == N
        for j, k in enumerate(shifts):
            if k >= 0:
                continue
            if self.h + k < 0:
                raise ArithmeticError("rescale the initial lattice")
            v = [r.term(self.h + k) if i == j else r.zero for i in range(N)]
            self.reduce(self.change(v, out=False), enlarge=True)
        return self.close()

    def observed(self):
        r = self.r
        rows = zip(*(self.change(x, out=True) for x in self.cols), strict=True)
        for row in rows:
            h = min(map(r.order, row))
            yield tuple(r.down(x, h)[0] % r.p for x in row)

    def neighbour(self, w):
        """Enlarge this lattice using W in M / pi M."""
        r = self.r
        if not w:
            return self
        old = sum(self.d)
        prev = [x.copy() for x in self.cols]
        for v in w:
            x = [r.zero] * N
            for z, c in zip(v, prev, strict=True):
                if z:
                    a = r.term(0, -z)
                    x = [r.sub(i, r.mul(a, j)) for i, j in zip(x, c, strict=True)]
            if min(map(r.order, x)) == 0:
                raise ArithmeticError("rescale the initial lattice")
            self.reduce([r.down(i, 1) for i in x], enlarge=True)
        assert old - sum(self.d) == len(w)
        self.close()
        assert old - sum(self.d) == len(w)
        return self


def span(rows, p):
    """Canonical reduced row basis over the prime residue field."""
    a = list(map(list, rows))
    k = 0
    for i in range(len(a[0]) if a else 0):
        j = next((j for j in range(k, len(a)) if a[j][i] % p), None)
        if j is None:
            continue
        a[k], a[j] = a[j], a[k]
        inv = pow(a[k][i], -1, p)
        v = a[k] = [(x * inv) % p for x in a[k]]
        for j, w in enumerate(a):
            if k != j and w[i] % p:
                a[j] = [(y - w[i] * x) % p for y, x in zip(w, v, strict=True)]
        k += 1
        if k == len(a):
            break
    return tuple(tuple(r) for r in a[:k])


def perp(rows, p):
    mat = span(rows, p)
    lead = {next(j for j, v in enumerate(row) if v): row for row in mat}
    return tuple(
        tuple(-lead[j][i] % p if j in lead else int(i == j) for j in range(N))
        for i in range(N)
        if i not in lead
    )


def transform(T, v, p):
    return tuple(sum(i * j for i, j in zip(row, v, strict=True)) % p for row in T)


def primal_hull(J, rows, p):
    """Least filtered submodule containing the supplied vectors."""
    w = span(rows, p)
    while True:
        u = [v[:CUT] + (0,) * (N - CUT) if any(v[:CUT]) else v for v in w]
        y = span(w + tuple(transform(J, v, p) for v in u), p)
        if len(y) == len(w):
            return w
        w = y


def dual_hull(T, rows, p):
    """Least dual filtered submodule containing the observation rows."""
    w = span(rows, p)
    while True:
        # The dual step is in the first CUT coordinates. Eliminate
        # the last N-CUT first to obtain the intersection.
        a = span((v[CUT:] + v[:CUT] for v in w), p)
        u = [
            (0,) * CUT + v[: N - CUT]
            if any(v[: N - CUT])
            else v[N - CUT :] + (0,) * (N - CUT)
            for v in a
        ]
        y = span(w + tuple(transform(T, v, p) for v in u), p)
        if len(y) == len(w):
            return w
        w = y


def dual_operator(J, p):
    d = len(J)
    aug = span([list(v) + [int(i == j) for j in range(d)] for i, v in enumerate(J)], p)
    assert all(
        row[:d] == tuple(int(i == j) for j in range(d)) for i, row in enumerate(aug)
    )
    return list(zip(*(row[d:] for row in aug), strict=True))


def optimality(m, *, ties=None):
    """Check all unions of the singleton closures, retaining exact witnesses."""
    p = m.r.p
    J = m.certify()
    T = dual_operator(J, p)
    seen = {}
    atoms = []
    for v in m.observed():
        key = span([v], p)
        if key not in seen:
            w = dual_hull(T, key, p)
            assert dual_hull(T, w, p) == w
            seen[key] = w
        atoms.append(seen[key])
    # Each flat carries the maximum number of readings spanning it.
    basis = {(): ()}
    for j, w in enumerate(atoms):
        for old, chosen in list(basis.items()):
            v = span(old + w, p) if old != w else w
            if len(basis.get(v, ())) < len(chosen) + 1:
                basis[v] = chosen + (j,)
    order = min(
        ((len(k) - len(x), len(k), x, k) for k, x in basis.items() if k and len(k) < N),
        default=None,
    )
    diff = min((len(k) - len(x) for k, x in basis.items()))
    if diff < 0:
        assert order and order[0] == diff
    if ties is not None:
        assert diff == 0
        for flat, chosen in basis.items():
            if 0 < len(flat) < N and len(flat) == len(chosen):
                w = perp(flat, p)
                assert primal_hull(J, w, p) == span(w, p)
                ties.append((chosen, w))
    if order:
        u = perp(order[3], p)
        assert dual_hull(T, order[3], p) == order[3]
        assert primal_hull(J, u, p) == span(u, p)
    return {
        "closures": len(basis),
        "ranks": [len(w) for w in atoms],
        "minimum_proper_slack": order[0] if order else None,
        "maximizer": list(order[2]) if order else None,
        "whole_slack": diff,
    }, perp(order[3], p) if order else ()


def budgets(m, prices, limit=N):
    """Least homogeneous extension from the coordinate seed. m is its closure."""
    from copy import deepcopy

    x = deepcopy(m)
    shifts = [0] * N
    trials = []
    for trial in range(limit):
        g = x.gauges()
        update = [min(s, d + h) for s, d, h in zip(shifts, prices, g, strict=True)]
        trials.append({"shifts": shifts, "projection": g})
        if update == shifts:
            x.certify()
            actual, _ = x.individual()
            assert all(i <= j for i, j in zip(actual, prices, strict=True))
            return x, trials
        if max(update) < 0 or trial == N - 1:
            return None, trials
        x.adjoin(update)
        shifts = update
    raise AssertionError("iteration limit")


def depth_price(m):
    """Find the smallest common price by the homogeneous closure test."""
    low = -max(m.gauges())
    upper = m.profile()["depth"]
    y = m
    assert low <= upper
    while low < upper:
        d = (low + upper) // 2
        x, _ = budgets(m, [d] * N)
        if x is None:
            low = d + 1
        else:
            y = x
            upper = d
    assert y.profile()["depth"] == upper
    if y is m:
        good = [{"shifts": [0] * N, "projection": m.gauges()}]
        if max(-i for i in m.gauges()) > upper:
            y, good = budgets(m, [upper] * N)
    else:
        y, good = budgets(m, [upper] * N)
    assert y is not None
    cheaper, bad = budgets(m, [upper - 1] * N)
    assert cheaper is None
    return {"minimum": upper, "feasible": good, "infeasible": bad}


def minimize(seed, limit=500):
    """Descent with a check of the actual volume change at every step."""
    from copy import deepcopy

    m = deepcopy(seed)
    trace = []
    for _ in range(limit):
        a, w = optimality(m)
        delta = a["whole_slack"]
        old = m.length()
        if delta == 0:
            return m, trace, a
        trace.append((old, delta, len(w), a["closures"]))
        m.neighbour(w)
        assert m.length() == old + delta
    raise AssertionError("no optimization result within limit")


def label(g):
    return tuple(i - min(g) for i in g)


def all_best(seed, limit=500):
    """Enumerate all homothety classes with least length."""
    from copy import deepcopy

    opt, trace, _ = minimize(seed)
    ell = opt.length()
    queue = [opt]
    known = {label(opt.gauges()): 0}
    vertices = []
    for m in queue:
        assert len(queue) <= limit and m.length() == ell
        ties = []
        check, _ = optimality(m, ties=ties)
        g = m.gauges()
        prices, points = m.individual()
        prof = m.profile()
        assert max(prices) == prof["depth"] and prof["length"] == ell
        J = m.certify()
        A = [primal_hull(J, [v], m.r.p) for v in points]
        rho = list(m.observed())
        hits = [
            [i for i, r in enumerate(rho) if any(transform(a, r, m.r.p))] for a in A
        ]
        assert all(hits)
        neighbours = []
        for chosen, w in ties:
            target = [x - int(i not in chosen) for i, x in enumerate(g)]
            k = label(target)
            if k not in known:
                y = deepcopy(m).neighbour(w)
                assert y.gauges() == target
                known[k] = len(queue)
                queue.append(y)
            neighbours.append(known[k])
        vertices.append(
            {
                **prof,
                "prices": prices,
                "check": check,
                "neighbours": sorted(neighbours),
                "primal_dimensions": [len(a) for a in A],
                "cross_minimizers_by_column": hits,
            }
        )
    for i, rec in enumerate(vertices):
        assert i not in rec["neighbours"]
        for j in rec["neighbours"]:
            assert i in vertices[j]["neighbours"]
    return opt, {"minimum": ell, "descent": trace, "classes": vertices}


def matched(rows):
    """Match columns to distinct tight rows by alternating paths."""
    match = {}

    def add(j, seen):
        for i in rows[j]:
            if i in seen:
                continue
            seen.add(i)
            if i not in match or add(match[i], seen):
                match[i] = j
                return True
        return False

    if not all(add(j, set()) for j in range(len(rows))):
        return None
    inverse = {j: i for i, j in match.items()}
    return [inverse[j] for j in range(len(rows))]


def compute(p, t, h):
    seed = Closure(s.prior(t, p), p, h).close()
    seed.certify()
    initial = seed.profile()
    assert initial["depth"] == max(seed.individual()[0])
    _, model = all_best(seed)
    return finish(model, initial, h, seed)


def finish(model, initial, h, seed=None):
    """Complete price certificates, also from saved all_best records."""
    el = model["classes"]
    fixed, totals = set(), set()
    for x in el:
        a = x["cross_minimizers_by_column"]
        m = matched(a)
        assert m is not None and sorted(m) == list(range(N))
        assert all(m[j] in a[j] for j in range(N))
        x["minimum_sum_assignment"] = m
        sharp = [j for j in range(N) if j in a[j]]
        x["individual_minimized"] = sharp
        if any(x["prices"][j] == x["depth"] for j in sharp):
            fixed.add(x["depth"])
        totals.add(sum(x["prices"]))
    assert len(totals) == 1
    assert len(fixed) <= 1
    depth = min(x["depth"] for x in el)
    if fixed:
        assert depth == max(fixed)
    else:
        if seed is None:
            raise ValueError("the depth lower bound needs a fresh closure")
        model["budgets"] = depth_price(seed)
        assert depth == model["budgets"]["minimum"]
    model["least_depth"] = depth
    model["least_price_sum"] = totals.pop()
    model["initial"] = initial
    model["seed_power"] = h
    return model


def run():
    return build(lambda p, t, h: compute(p, t, h) if t > 0 else compact(p, t, h))


def compact(p, t, h):
    """One optimum and the independent depth test, without class enumeration."""
    seed = Closure(s.prior(t, p), p, h).close()
    seed.certify()
    initial = seed.profile()
    assert initial["depth"] == max(seed.individual()[0])
    budget = depth_price(seed)
    m, _, check = minimize(seed)
    return brief(initial, h, budget, m.profile(), check)


def brief(initial, h, budget, profile, check):
    assert check["whole_slack"] == 0 and profile["depth"] == budget["minimum"]
    return {
        "initial": initial,
        "seed_power": h,
        "least_depth": budget["minimum"],
        "minimum": profile["length"],
        "budgets": budget,
        "representative": {**profile, "check": check},
    }


def build(evaluate):
    s.basis_check()
    out = []
    for p, h, ell, d, n in (
        (2, 200, 938, 124, 13),
        (3, 170, 645, 111, 1),
        (101, 150, 517, 63, 1),
    ):
        for t in (3, -3):
            r = evaluate(p, t, h)
            assert (r["minimum"], r["least_depth"]) == (ell, d)
            if t > 0:
                c = r["classes"]
                assert len(c) == n and all(x["depth"] == d for x in c)
                if n > 1:
                    degrees = sorted(len(x["neighbours"]) for x in c)
                    assert degrees == [1, 1] + [2] * (n - 2)
            out.append({"p": p, "t": t, **r})
    return {"labels": ["".join(map(str, sorted(v))) for v in s.PTS], "cases": out}
