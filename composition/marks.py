"""Cycle, tangent and normalized signing tests on the Pascal panel."""
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
from time import perf_counter_ns

from .cycles import direction, graphs
from .geometry import basis, indices, multiply
from .lift import support
from .obstruction import _eliminate, digit, representatives, replay
from .panels import bits
from .pascal import _readings, _signings, order_marks
from .recovery import sources
from .search import minimum_recipes


def minimum_rows(failures):
    """Hit each nonempty erroneous row set with a minimum set of scalar readings."""
    @lru_cache(None)
    def cover(todo):
        if not todo:
            return ()
        block = min(todo, key=lambda x: (len(x), sorted(x)))
        return min(((key,) + cover(tuple(s for s in todo if key not in s))
                    for key in sorted(block)), key=len)

    essential = []
    for row in sorted(set(failures), key=lambda x: (len(x), sorted(x))):
        if not row:
            raise ValueError("unobservable error")
        if not any(smaller <= row for smaller in essential):
            essential.append(row)
    return cover(tuple(essential))


def _marked(column, width, mask):
    square, _ = _readings(column, width)
    for k, x in column.items():
        ij, o = divmod(k, width)
        i, j = divmod(ij, width)
        if mask & (1 << j):
            square[o, i] += x
    return {k: 1 for k, x in square.items() if x % 2}


def _gap(system, n, mask):
    # Rank loss inside the derivative image, including shared parameters.
    columns = []
    labels = {}
    for c in system.columns:
        row = _marked(c, n, mask)
        columns.append(sum(1 << labels.setdefault(k, len(labels)) for k in row))
    return system.ranks[0] - len(basis(columns))


def _affine(recipe, system, width):
    free = [j for j, (term, leg, i) in enumerate(system.slots)
            if leg == 2 or i != next(indices(recipe[term][leg]))]
    ones = (1 << width)-1
    kernel, _, origin, _ = _eliminate([_marked(system.columns[j], width, ones) for j in free],
                                      _marked(system.rhs, width, ones), 2)
    if origin is None:
        raise ValueError("expected a signed control")

    def pack(row):
        return sum(1 << free[j] for j in row)

    return pack(origin), tuple(map(pack, kernel))


def certificate(recipe, target, width):
    """Sufficient condition for exact signed recovery without enumerating signings."""
    n = width
    shape = (n,)*3
    base = representatives(shape, recipe)
    system = digit(shape, base, target, fixed=True)
    arcs = graphs(shape, recipe, target)
    chords = [(o, i, j) for o, a in enumerate(arcs) for i, j in order_marks(a)]
    visits = replay(shape, base)
    large = [set() for _ in range(n)]
    for k, (v, t) in enumerate(zip(visits, target)):
        ij, o = divmod(k, n)
        if v+abs(t) >= 4:
            large[o].add(divmod(ij, n))
    forest = not any(order_marks(g) for g in large)
    gap = _gap(system, n, (1 << n)-1)
    if not chords:
        return dict(proved=True, degree_checks=0, gap=gap, forest=forest)
    origin, kernel = _affine(recipe, system, n)
    checks = 0
    for weight in range(3):
        for directions in combinations(kernel, weight):
            word = origin
            for delta in directions:
                word ^= delta
            terms = system.change(base, dict.fromkeys(indices(word), -1))
            error = {k: x-y for k, (x, y) in enumerate(zip(replay(shape, terms), target))
                     if x != y}
            square, rows = _readings(error, n)
            if any(x % 4 for x in (*square.values(), *rows.values())):
                raise ArithmeticError("incorrect affine origin or kernel")
            for o, i, j in chords:
                chord = error.get((i*n+j)*n+o, 0)
                folded = sum(x for (u, a, b), x in square.items() if a != b and o == u)
                # With no tangent gap the zero functional suffices.
                if (2*chord - (folded if gap else 0)) % 8:
                    return dict(proved=False, degree_checks=checks, gap=gap, forest=forest)
            checks += 1
    return dict(proved=forest, degree_checks=checks, gap=gap,
                forest=forest, parameters=len(kernel))


def _probe(side, recipe):
    n = side**2
    shape = (n,)*3
    target = bits(shape, multiply(side))
    arcs = graphs(shape, recipe, target)
    system = digit(shape, representatives(shape, recipe), target, fixed=True)
    proof = certificate(recipe, target, n)
    if not proof["proved"]:
        raise ArithmeticError("no one-direction sign certificate")
    ones = (1 << n)-1
    exact, mod4 = [0]*3, [0]*3
    cases, failures = [], set()
    energies = Counter()
    for terms, error in _signings(side, recipe):
        square, rows = _readings(error, n)
        for modulus, counts in ((4, mod4), (0, exact)):
            for idx, col in enumerate((square, rows, error)):
                if any((v % modulus if modulus else v) for v in col.values()):
                    break
                counts[idx] += 1
        if error and not any(square.values()):
            failures.add(frozenset(k for k, x in rows.items() if x))
            energies[sum(x*x for x in error.values())] += 1
        if side == 2:
            cases.append((terms, not error))
    if exact[1] != exact[2] or (not proof["gap"] and mod4[1] != mod4[2]):
        raise ArithmeticError("replay contradicts certificate")
    return dict(recipe=recipe, pairs=sum(i < j and (j, i) in a for a in arcs for i, j in a),
                cycles=sum(len(order_marks(a)) for a in arcs), extra=direction(arcs, n),
                tangent_square=_gap(system, n, 0), proof=proof,
                exact=exact, mod4=mod4, rows=minimum_rows(failures),
                false_square_norm_squared=energies), cases, failures


def _timed(panel, kind):
    """Charge construction, signs, all coefficient updates and the final comparison."""
    start = perf_counter_ns()
    marked = kind != "ordered"
    totals = Counter()
    for recipe, cases in panel:
        visits = [(k, i, j, o) for k, g in enumerate(recipe)
                  for i, j, o in product(*map(indices, g))]
        target = bits((4,)*3, multiply(2))
        if marked:
            if kind == "minimal":
                failures = set()
                for _, error in _signings(2, recipe):
                    square, rows = _readings(error, 4)
                    if error and not any(square.values()):
                        failures.add(frozenset(k for k, x in rows.items() if x))
                keys = minimum_rows(failures)
            else:
                # Include the structural certificate once per support.
                if not certificate(recipe, target, 4)["proved"]:
                    raise ArithmeticError("missing proof")
                keys = tuple(product(range(4), repeat=2))
            readings = {k: i for i, k in enumerate(keys)}
            sites = [(i, j, o) for i in range(4) for j in range(i, 4) for o in range(4)]
            address = {x: i for i, x in enumerate(sites)}
            plan = [(k, i, j, o, address[min(i, j), max(i, j), o], readings.get((o, i)))
                    for k, i, j, o in visits]
            square, rows = _readings(dict(enumerate(target)), 4)
            goal = [square[o, i, j] for i, j, o in sites]
            margin = [rows[key] for key in keys]
        else:
            plan = [(k, i, j, o, (i*4+j)*4+o) for k, i, j, o in visits]
            goal = list(target)
        addresses = len(plan) + (sum(p[-1] is not None for p in plan) if marked else 0)
        totals["addresses"] += addresses
        totals["updates"] += len(cases)*addresses
        for terms, expected in cases:
            result = [0]*len(goal)
            if marked:
                row = [0]*len(margin)
                for k, i, j, o, a, b in plan:
                    x, y, z = terms[k]
                    v = x[i]*y[j]*z[o]
                    result[a] += v
                    if b is not None:
                        row[b] += v
                ok = result == goal and row == margin
            else:
                for k, i, j, o, pos in plan:
                    x, y, z = terms[k]
                    result[pos] += x[i]*y[j]*z[o]
                ok = result == goal
            if ok != expected:
                raise ArithmeticError("compiled check disagrees with full replay")
    totals["nanoseconds"] = perf_counter_ns()-start
    return totals


def comparisons(cache=None):
    from .jets import controls
    rows, panel, failures = [], [], set()
    ids = Counter()
    target = bits((4,)*3, multiply(2))
    for recipe in minimum_recipes((4,)*3, multiply(2), 7):
        row, cases, failed = _probe(2, recipe)
        failures.update(failed)
        rows.append(row)
        panel.append((recipe, cases))
        for p in permutations(range(4)):
            arcs = graphs((4,)*3, recipe, target, p)
            ids[sum(len(order_marks(a)) for a in arcs)] += 1
    extra = direction([a for r, _ in panel for a in graphs((4,)*3, r, target)], 4)
    large = {name: _probe(3, tuple(support(g.factors) for g in scheme.terms))[0]
             for name, scheme in sources(cache)}
    timing = {key: [_timed(panel, key) for _ in range(5)]
              for key in ("ordered", "square_rows", "minimal")}
    return dict(two=rows, three=large, common_extra=extra, common_rows=minimum_rows(failures),
                identifications=ids,
                timing=timing, controls=controls())
