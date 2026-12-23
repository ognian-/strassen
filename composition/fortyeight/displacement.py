"""Global producer and tied-return placement with the two-slot arena."""

from itertools import combinations

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

from ..fortyfive.displacement import b, get, inv, solve, wires


def run(times, inputs, *, radius=4, zero=False, audit=None):
    name, r, f, k, order, _n, returns, *_ = b.get("boxes")["rows"][41]
    raw = b.circuits()[name]
    base = b.schedule(raw, r, f, k)[0]
    peak = get("returns")["peak"]
    pool = {t: w for t, w, *_ in b.shared(base, returns)["trace"]}
    assert all(b.shared([x] * 9, [])["trace"][0][1] == 1600 for x in base[41:])
    assert all(peak - w == 2 for t, w in pool.items() if t >= 50)
    prod = [abs(x) - 17 for t, x in returns]
    idx = range(16)
    jobs = range(43, 74)
    ids = IDPool()
    lit = ids.id
    clauses = []

    def limit(xs, k):
        if k < len(xs):
            clauses.extend(
                CardEnc.atmost(xs, k, vpool=ids, encoding=EncType.cardnetwrk).clauses
            )

    def one(xs):
        clauses.append(xs)
        limit(xs, 1)

    def disj(xs):
        z = ids.id()
        clauses.append([-z, *xs])
        clauses.extend([z, -x] for x in xs)
        return z

    def both(x, y):
        return -disj([-x, -y])

    def window(i):
        return range(max(43, i - radius), min(i + radius + 1, 74))

    def place(i, j):
        return lit(("p", i, j))

    for i in jobs:
        one([place(i, j) for j in window(i)])
        one([place(j, i) for j in window(i)])
    inversions = []
    for i, j in combinations(jobs, 2):
        a, c, d = raw["ops"][order[j] - 17]
        must = order[i] in (abs(a), 0 if d else abs(c))
        if j - i >= 8:
            continue
        z = lit(("inv", i, j))
        inversions.append(z)
        if must:
            clauses.append([-z])
        for x in window(i):
            for y in window(j):
                if x > y:
                    clauses.append([-place(i, x), -place(j, y), z])
    # date[i] > t iff one of the first i+1 producers is in slot >=t.
    late = {
        (i, t): disj([place(j, x) for j in prod[: i + 1] for x in window(j) if x >= t])
        for i in idx
        for t in range(43, 75)
    }

    def read(i, j):
        return lit(("read", i, j))

    for i in idx:
        one([read(i, j) for j in idx])
        one([read(j, i) for j in idx])
        for j in range(i):
            for t in range(43, 75):
                clauses.extend(
                    [
                        [-read(x, y), -late[i, t], late[j, t]]
                        for x, y in ((i, j), (j, i))
                    ]
                )
    # At date i a slot j expires when its producer is at x with date[i]>x+9.
    expired = {}
    for i in idx:
        for j in range(max(0, i - 1), 16):
            z = lit(("expired", i, j))
            expired[i, j] = z
            for u, p in enumerate(prod):
                for x in window(p):
                    if x + 9 <= 74:
                        clauses.append([-read(j, u), -place(p, x), -late[i, x + 9], z])
    keep = [lit(("k", i)) for i in idx]
    payments = []
    extras = []
    for i in idx:
        used = list(range(max(0, i - 1), i + 1))
        live = [expired[i, j] for j in used]
        # At a read, each expired participant needs scratch in addition
        # to any retained coefficient.
        limit(
            live + [both(keep[j], expired[i, j]) for j in range(max(0, i - 1), 16)], 2
        )
        payments.extend(live)
        extras.extend(both(expired[i, j], -keep[j]) for j in used)

    # First two reads precede all later groups and cannot expire at an
    # early date (<50). The only possible retain counts are zero and one.
    def check(arr):
        ids = dict(enumerate(range(17)))

        def value(x):
            return ids[abs(x)] * (1 if x >= 0 else -1)

        ops = []
        for i in arr:
            a, c, d = raw["ops"][order[i] - 17]
            ops.append([value(a), c if d else value(c), d])
            ids[order[i]] = len(ops) + 16
        outs = list(map(value, raw["outputs"]))
        seq = wires({"ops": ops, "outputs": outs})
        assert seq == [base[i] for i in arr]
        new = []
        for v in outs:
            new.append([max(new[-1][0] if new else 0, abs(v) - 16), v])
        assert pool == {t: w for t, w, *_ in b.shared(seq, new)["trace"]}
        z = solve(new, pool, peak)
        return [inv(arr), z[0], arr, new, z[1]]

    # Minimize payments separately, then price the extra unit for
    # each nonretained read. Enumerate the nondominated pairs.
    if audit:
        return audit(clauses, expired, payments, extras, ids)
    rows = []
    with Solver(name="cadical195", bootstrap_with=clauses) as solver:
        from functools import cache

        @cache
        def bound(index, k):
            X = [payments, extras, inversions][index]
            h = ids.id()
            C = CardEnc.atmost(X, k, vpool=ids, encoding=EncType.cardnetwrk)
            for c in C.clauses:
                solver.add_clause([-h, *c])
            return h

        ceiling = len(inversions)
        for m in range(1 if zero else 10):
            for h in range(m + 1):
                if ceiling < 0:
                    break
                best = None
                lo, hi = -1, ceiling + 1
                while hi - lo > 1:
                    v = hi - 1 if best is None else (lo + hi) // 2
                    if not solver.solve(
                        assumptions=[bound(0, m), bound(1, h), bound(2, v)]
                    ):
                        if best is None:
                            break
                        lo = v
                        continue
                    M = set(solver.get_model())
                    arr = list(range(43)) + [
                        next(i for i in window(j) if place(i, j) in M) for j in jobs
                    ]
                    hi = inv(arr)
                    assert lo < hi <= v
                    best = arr
                if best:
                    z = check(best)
                    assert z[1] <= 15 * m + h
                    rows.append([m, h, z])
                    ceiling = hi - 1
    return {"clauses": len(clauses), "rows": rows}
