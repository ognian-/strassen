"""Literal three-column projections, competing supports and prefix obligations."""

from collections import Counter
from itertools import combinations, permutations, product
from time import perf_counter

from ..twentyfive import incidence as old
from .common import get
from .digits import projected

u, route = old.u, old.route


def signed(pivots, kernel, binary, depth):
    # Independent negative lift for the last column. Work one digit at a
    # time and pivot in descending order in the fixed ambient frame.
    width = len(pivots[0][2])
    vectors = [old.unpack(m, width) for m in kernel]
    vectors[-1] = [-x for x in vectors[-1]]
    piv = {b.bit_length(): (i, j, b, v) for i, (j, b, v) in enumerate(pivots)}
    q = 1 << (depth - 1)
    for c in product(range(q), repeat=len(kernel)):
        if not any(c):
            continue
        row = [sum(a * b for a, b in zip(c, t)) for t in zip(*vectors)]
        mask = 0
        for d in range(depth - 1):
            m = u.parity(row)
            while m:
                p = piv.get(m.bit_length())
                if not p or p[1] > d:
                    break
                i, j, b, v = p
                mask |= 1 << i
                row = [x - y for x, y in zip(row, v)]
                m ^= b
            if m:
                break
            row = [x // 2 for x in row]
        else:
            yield mask, binary(u.parity(row)), (*c[:-1], -c[-1] % q)


def repair(state, fresh, kernel, binary, carry):
    pivots = [(j, m, v) for j, g in enumerate(state) for m, v in g]
    bare = [u.basis(list(map(binary, s))) for s in u.flags(state)]
    want = u.flags(fresh)
    needs = []
    gains = []
    tests = 0
    for d, (g, h) in enumerate(zip(bare, want), 1):
        extra = len(h) - len(g)
        if len(u.basis(g + h)) != len(h):
            raise ArithmeticError("subspace")
        if not extra:
            continue
        a = list(old.solve(pivots, kernel, binary, d))
        if len(kernel) == 3:
            b = list(signed(pivots, kernel, binary, d))
            if sorted(a) != sorted(b):
                raise ArithmeticError("sign")
            tests += len(a)
        grouped = {}
        for m, v, c in a:
            if len(u.basis(g + [v])) == len(g):
                continue
            if len(u.basis(h + [v])) != len(h):
                raise ArithmeticError("residual")
            z = next((x for x in grouped if len(u.basis(g + [v ^ x])) == len(g)), v)
            grouped.setdefault(z, []).append(m)
        if not 0 < extra <= len(kernel):
            raise ArithmeticError("rank")
        covers = []
        for vs in combinations(grouped, extra):
            if len(u.basis(g + list(vs))) != len(h):
                continue
            offers = [old.minimal(grouped[v]) for v in vs]
            covers.extend(offers[0] if extra == 1 else old.combine(*offers))
        needs.append(old.minimal(covers))
        gains.append([d, extra])
    options = [0] if not needs else needs[0] if len(needs) == 1 else old.combine(*needs)
    for m in options:
        rows = [tuple(x << d for x in carry(v)) for i, (d, b, v) in enumerate(pivots) if m >> i & 1]
        f = [u.basis(x + y) for x, y in zip(bare, u.flags(u.reduce_flags(rows)))]
        if not u.same(f, want):
            raise ArithmeticError("transport")
    return options, gains, tests


def minimum(g):
    return [v for v in g if v.bit_count() == g[0].bit_count()]


def cube(n, names, base, first, second, cols, records):
    before = route.rebase(n, names, base)
    singles = {}
    for i in range(len(names)):
        if i in base:
            continue
        loops = route.rebase(n, names, [*base, i])
        if len(loops) == len(before) - 1:
            singles[i] = old.projection(before, loops)[0]
    raw = {b: u.observe(before, b) for b in cols}

    def start(labels, matrix):
        if base:
            return u.reduce_flags(r for b in labels for r in matrix[b])
        st = None
        for b in labels:
            st = u.reduce_flags(matrix[b], st)
        return st

    labels = [(*u.BASES, *r[0][1]) if base else r[0][1] for r in records]
    starts = [start(v, raw) for v in labels]
    memo = {}

    def calc(addr):
        if addr in memo:
            return memo[addr]
        loops = route.rebase(n, names, [*base, *addr])
        carry = projected(before, loops)
        matrix = {b: u.observe(loops, b) for b in cols}
        if any([w for r in raw[b] if any(w := carry(r))] != matrix[b] for b in cols):
            raise ArithmeticError("rows")
        kernel = [singles[i] for i in addr]
        if len(u.basis(kernel)) != len(addr):
            raise ArithmeticError("independent")
        cache = {}

        def binary(m):
            if m not in cache:
                cache[m] = u.parity(carry(old.unpack(m, len(before))))
            return cache[m]

        if any(any(carry(old.unpack(m, len(before)))) for m in kernel):
            raise ArithmeticError("lift")
        ans = [repair(s, start(v, matrix), kernel, binary, carry) for s, v in zip(starts, labels)]
        memo[addr] = ans
        return ans

    out = []
    for i in singles:
        addr = [first, second, i]
        if i in addr[:2] or len(route.rebase(n, names, [*base, *addr])) != len(before) - 3:
            continue
        rows = [calc(tuple(a for j, a in enumerate(addr) if mask >> j & 1)) for mask in range(1, 8)]
        destinations = route.rebase(n, names, [*base, *addr])
        direct = projected(before, destinations)
        for word in permutations(addr):
            hops = []
            prev = before
            for j in range(3):
                nxt = route.rebase(n, names, [*base, *word[: j + 1]])
                hops.append(old.projection(prev, nxt)[1])
                prev = nxt
            for t in range(len(before)):
                e = old.unpack(1 << t, len(before))
                if hops[2](hops[1](hops[0](e))) != direct(e):
                    raise ArithmeticError("order")
        for r, case in zip(records, zip(*rows)):
            menus = [s[0] for s in case]
            if menus[:3] != r[1:4]:
                raise ArithmeticError(("XXV", menus[:3], r[1:4]))
            final = minimum(menus[-1])
            joint = old.combine(*menus)
            paths = []
            for a, b, c in permutations([1, 2, 4]):
                path = old.combine(menus[a - 1], menus[(a | b) - 1], menus[-1])
                eligible = [
                    m
                    for m in final
                    if any(v & m == v for v in menus[a - 1])
                    and any(v & m == v for v in menus[(a | b) - 1])
                ]
                paths.append([minimum(path), eligible])
            out.append([r[0], addr, menus, case[-1][1], case[-1][2], paths, joint])
    return out


def stats(rows):
    counts = Counter()
    for key, addr, menus, gain, checks, paths, joint in rows:
        counts["cases"] += 1
        counts["signed"] += checks
        for d, k in gain:
            counts[f"gain{d}_{k}"] += 1
        end = minimum(menus[-1])
        counts["final_ties"] += len(end) > 1
        counts["joint_ties"] += len(minimum(joint)) > 1
        counts["unchanged"] += set(end) == set(minimum(menus[2]))
        counts["old_both"] += set(minimum(menus[2])) <= set(end)
        counts["retained_both"] += set(minimum(menus[2])) <= set(minimum(joint))
        counts["extra"] += joint[0].bit_count() - end[0].bit_count()
        sets = [set(a) for a, b in paths]
        keep = [set(b) for a, b in paths]
        counts["pairwise"] += all(a & b for a, b in combinations(sets, 2))
        counts["common"] += bool(set.intersection(*sets))
        counts["someorder"] += any(keep)
        counts["allorders"] += all(keep)
        counts["samechoice"] += bool(set.intersection(*keep))
        counts["samecost"] += len(set(a[0].bit_count() for a, b in paths)) == 1
    return counts


def run(times, inputs):
    panel = get("incidence")
    if panel["control"] != [50, 71, 1130]:
        raise ArithmeticError("controls")
    source = old.source
    graphs = source.extract(get("geometry", source.NINE)["full"])
    out = {}
    for key, size in (("digits", 2), ("incidence", 91)):
        t = perf_counter()
        group = panel[key]
        records = [r for r in group["data"]["supports"] if len(minimum(r[3])) > 1]
        if len(records) != size:
            raise ArithmeticError("ties")
        data = []
        for x in sorted({v[0][0] for v in records}):
            subset = [v for v in records if v[0][0] == x]
            cols = {j for v in subset for j in v[0][1]}
            if key == "digits":
                n = 3085553
                cols.update(u.BASES)
                base = next(t[2] for t in old.histories() if t[0] == x)
                _, i, j, *_ = next(v for v in group["cases"] if v[0] == x)
            else:
                n = x
                base = []
                _, i, j, _ = next(v for v in group["panels"] if v[0] == x)
            data.extend(cube(n, route.routes(n, graphs[n]), base, i, j, cols, subset))
        times[key] = perf_counter() - t
        out[key] = dict(initial=size, counts=stats(data), records=data)
    out["control"] = panel["control"]
    return out
