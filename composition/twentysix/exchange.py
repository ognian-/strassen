"""Free character shifts, physical paths and constrained labelled exchanges."""

from functools import cache
from itertools import product

from ..twentyfive import exchange as e
from .common import XXIII, get

ALPHABET = (1, -1, 2, -2)


@cache
def maps():
    return tuple(map(e.matrix, get("paths", XXIII)["geometry"]["maps"]))


@cache
def placement(category):
    row = next(b for b in get("exchange")["bills"] if b["category"] == category)
    p, q = [tuple((i, tuple(map(tuple, v))) for i, v in row[b]) for b in ("p", "q")]
    r, s, t, z = maps()
    return signatures(p, q, (r, z, e.dual(r), e.dual(s)))


def signatures(p, q, tables):
    r, z, rt, st = tables
    f = e.frame(p)
    return e.signature(f, e.project(q, r, rt)), e.signature(f, e.project(q, z, st))


def pair(k, l):
    x, f = e.compressed(k)
    y, g = e.compressed(l)
    points = [(x, y)]
    ids = {(x, y): 0}

    @cache
    def push(i, t):
        if not t:
            return i
        x, y = points[i]
        v = f(x, t - 1), g(y, t - 1)
        if v not in ids:
            ids[v] = len(points)
            points.append(v)
        return ids[v]

    @cache
    def reading(i):
        x, y = points[i]
        return len(e.echelon(x)), len(e.echelon(y))

    return push, reading


def physical(category):
    """Return hashable start, signed transition, and 18 rank coordinates.

    State entries retain labels a,b and a paired block ID in the order
    (0,0),(0,1),...,(2,2). Block IDs are local to this instance.
    """
    k, l = placement(category) if isinstance(category, str) else category
    push, read = pair(k, l)
    start = tuple((a, b, 0) for a, b in product(range(3), repeat=2))

    def step(state, letter):
        if letter not in ALPHABET:
            raise ValueError(letter)
        if abs(letter) == 1:
            return tuple(((a - letter * b) % 3, b, push(i, b)) for a, b, i in state)
        return tuple((a, (b - letter // 2 * a) % 3, push(i, a)) for a, b, i in state)

    def readings(state):
        return tuple(t for values in zip(*(read(i) for a, b, i in state)) for t in values)

    return start, step, readings


from collections import Counter
from time import perf_counter


def setup():
    r, s, t, z = maps()
    return r, z, e.dual(r), e.dual(s)


def free(k, l, n):
    f, g = e.law(k)[2], e.law(l)[2]
    for size in range(1, n + 1):
        for w in product((1, 2), repeat=size):
            if f(w) != g(w):
                return [w, f(w), g(w)]
    raise ArithmeticError("missing discrepancy")


def rebuild(row):
    w, label, rev = row
    col = e.matrix([w])[0]
    return dict(reversed(col.items())) if rev else col


def old_census():
    old = get("exchange")
    tables = setup()
    anchors = e.anchors()
    placements = set()
    counts = Counter()
    conjugacies = {}
    later = {}
    certificates = {}
    for i, rec in enumerate(old["lines"]):
        col = rebuild(rec)
        line = e.basis([col])
        options = [("alone", -1, line, line)]
        for j, (_, _, v) in enumerate(anchors):
            p = e.basis(v)
            full = e.basis(v + [col])
            options.extend([("both", j, full, full), ("second", j, p, full), ("first", j, full, p)])
        for label, j, p, q in options:
            if (p, q) in placements:
                continue
            placements.add((p, q))
            k, l = signatures(p, q, tables)
            code, first = e.compare(k, l)
            if code == "through6":
                c = e.conjugate(k, l)
                if c:
                    conjugacies.setdefault((k, l), [[i, j], label, c])
                    code = "intertwined"
                else:
                    if (k, l) not in later:
                        w, proof = e.late(k, l)
                        later[k, l] = [w, proof, []]
                    first, _, cases = later[k, l]
                    cases.append([[i, j], label])
                    code = str(len(first[0]))
            if first and (k, l) not in certificates:
                a = free(k, l, len(first[0])) if len(first[0]) <= 6 else e.unconstrained(k, l)[:3]
                certificates[k, l] = [label, i, j, p, q, a, first, 0]
            if first:
                certificates[k, l][-1] += 1
                counts[code, len(certificates[k, l][-3][0])] += 1
            else:
                counts[code, 0] += 1
    import json

    def check(v, key):
        if json.loads(json.dumps(v)) != old[key]:
            raise ArithmeticError(key)

    check(list(later.values()), "late")
    check(list(conjugacies.values()), "conjugacies")
    oldcounts = Counter()
    for tag, k, n in old["records"]:
        oldcounts[k] += n
    newcounts = Counter()
    for (tag, n), k in counts.items():
        newcounts[tag] += k
    if oldcounts != newcounts or len(placements) != old["placements"]:
        raise ArithmeticError("old")
    return dict(
        counts=[[*k, n] for k, n in sorted(counts.items())],
        total=len(placements),
        certificates=list(certificates.values()),
        later=list(later.values()),
        intertwiners=len(conjugacies),
    )


def replay_word(start, step, word):
    for letter in word:
        start = step(start, letter)
    return start


def totals(readings, x):
    r = readings(x)
    return (sum(r[:9]), sum(r[9:]))


def components():
    # Keep the actual legal actions and inverses, assigning alternating
    # channel names in each directed 4-cycle.
    from ..twentyfive.targets import ID, after, permute, unpack
    from .common import XXIV

    edge = {}
    for a, b, p, d, i, *_ in get("targets", XXIV)["records"]:
        v = permute(p, a), permute(p, b)
        assert after(unpack(d), unpack(i)) == ID
        edge[a, b] = v, d, i
    used = set()
    out = []
    for base in sorted(edge):
        if base in used:
            continue
        point = base
        row = []
        action = ID
        for j in range(4):
            if point in used:
                raise ArithmeticError("short")
            used.add(point)
            dest, d, i = edge[point]
            row.append([*point, d, i])
            point = dest
            action = after(unpack(d), action)
        if point != base or action != ID:
            raise ArithmeticError("return")
        out.append(row)
    if len(used) != 264:
        raise ArithmeticError("graph")
    return out


def constrained(keys, start, limit=60):
    root, step, read = physical(keys)
    todo = {(start, root): (1, ())}
    seen = set(todo)
    first = None
    for n in range(1, limit + 1):
        fresh = {}
        for (u, s), (count, w) in todo.items():
            for t in (1, -1):
                v = (u + t) % 4
                d = t * (1 + (u if t == 1 else v) % 2)
                k = v, step(s, d)
                if k in seen:
                    continue
                a, b = fresh.get(k, (0, w + (d,)))
                fresh[k] = (a + count, b)
        seen.update(fresh)
        if not fresh:
            return [first, None, n, len(seen), 0]
        goal = 0
        for (v, s), (count, w) in fresh.items():
            a, b = totals(read, s)
            if a != b:
                if not first:
                    first = [w, a, b]
                if v == start:
                    if not goal:
                        example = [w, a, b]
                    goal += count
        if goal:
            return [first, example, n, len(seen), goal]
        if len(seen) > 100000:
            break
        todo = fresh
    return [first, "pending", n, len(seen), len(fresh)]


def transfer(result):
    from ..twentyfive.targets import ID, after, unpack

    comps = components()
    rows = {}
    for category, keys in (("gap", gap_keys(result)), ("late1", placement("late1"))):
        starts = [(constrained if category == "gap" else single_block)(keys, i) for i in range(2)]
        confirmed = 0
        for component in comps:
            for origin in range(4):
                _, goal, *_ = starts[origin % 2]
                if not isinstance(goal, list):
                    continue
                t = ID
                u = origin
                for d in goal[0]:
                    v = (u + (1 if d > 0 else -1)) % 4
                    j = u if d > 0 else v
                    if 1 + j % 2 != abs(d):
                        raise ArithmeticError("label")
                    t = after(unpack(component[j][2 if d > 0 else 3]), t)
                    u = v
                if u != origin or t != ID:
                    raise ArithmeticError("holonomy")
                confirmed += 1
        rows[category] = dict(results=starts, closed=confirmed)
    return dict(cycles=comps, panels=rows)


def gap_records(result):
    return [v for v in result["certificates"] if len(v[-2][0]) > len(v[-3][0])]


def gap_keys(result):
    ((_, i, j, p, q, *_),) = gap_records(result)
    return signatures(p, q, setup())


def direct(result):
    ((_, i, j, p, q, a, b, _),) = gap_records(result)
    controls = []
    for v in e.anchors()[:2]:
        y = e.basis(v[2])
        f, g = e.probes(y, y, maps(), "fixed")
        controls.append([e.old.compare(f, g)["first"], [f[0]["swap"], g[0]["swap"]]])
    if controls[0][1] != [36, 38] or controls[1][0] != [(1, 1), 18, 15]:
        raise ArithmeticError("old")
    f, g = e.probes(p, q, maps(), "fixed")
    keys = gap_keys(result)
    root, step, read = physical(keys)
    verified = []
    for n in (1, 2, 3):
        for w in product(ALPHABET, repeat=n):
            x, y = totals(read, replay_word(root, step, w))
            if n <= 2 or w == tuple(b[0]):
                if [x, y] != [e.old.shear(w, v[2]) for v in (f, g)]:
                    raise ArithmeticError("direct")
            if x != y and n < 3:
                raise ArithmeticError("short")
            verified.append([w, x, y])
    eq = e.probes(p, q, maps(), "coherent")
    return dict(controls=controls, words=verified, gap=[i, j, a, b], coherent=[v[0] for v in eq])


def run(times, inputs):
    started = perf_counter()
    result = old_census()
    times["placements"] = perf_counter() - started
    started = perf_counter()
    result["check"] = direct(result)
    result["transfer"] = transfer(result)
    times["validation"] = perf_counter() - started
    return result


def single_block(keys, start):
    """Union of all shortest paths in nine separate block searches."""
    root, step, read = physical(keys)
    push, payment = pair(*keys)
    heads = {(start, a, b, 0): [] for a, b in product(range(3), repeat=2)}
    frontier = list(heads)
    layers = [len(frontier)]
    first = None
    while frontier:
        fresh = {}
        for src in frontier:
            u, a, b, i = src
            for sign in (1, -1):
                v = (u + sign) % 4
                d = sign * (1 + (u if sign == 1 else v) % 2)
                if abs(d) == 1:
                    y = (v, (a - sign * b) % 3, b, push(i, b))
                else:
                    y = (v, a, (b - sign * a) % 3, push(i, a))
                if y not in heads:
                    fresh.setdefault(y, []).append((src, d))
        heads.update(fresh)
        frontier = list(fresh)
        layers.append(len(frontier))
        for closed in [True] if first else [False, True]:
            goals = {
                k
                for k in frontier
                if (k[0] == start or not closed) and len(set(payment(k[-1]))) > 1
            }
            if not goals:
                continue
            # Keep only prefixes of shortest single-summand discrepancies.
            # Group words by the resulting active character states and
            # add signed discrepancies exactly to account for cancellation.
            active = goals
            arcs = []
            while active and heads[next(iter(active))]:
                links = {(v, d): k for k in active for v, d in heads[k]}
                arcs.append(links)
                active = {v for v, d in links}
            if len(arcs) != len(layers) - 1:
                raise ArithmeticError("prefix")
            paths = {tuple(sorted(active)): (1, ())}
            records = 0
            for links in reversed(arcs):
                new = {}
                for states, (count, word) in paths.items():
                    u = states[0][0]
                    for sign in (1, -1):
                        d = sign * (1 + (u if sign == 1 else (u - 1) % 4) % 2)
                        seq = tuple(sorted(links[k, d] for k in states if (k, d) in links))
                        if seq:
                            num, w = new.get(seq, (0, word + (d,)))
                            new[seq] = num + count, w
                paths = new
                records += len(paths)
            total = winner = 0
            example = None
            for states, (count, w) in paths.items():
                total += count
                a, b = map(sum, zip(*(payment(k[-1]) for k in states)))
                if a != b:
                    winner += count
                    if not example:
                        x, y = totals(read, replay_word(root, step, w))
                        if x - y != a - b:
                            raise ArithmeticError("product")
                        example = [w, x, y]
            if not winner:
                raise ArithmeticError("cancellation")
            if not closed:
                first = example
            else:
                return [first, example, len(arcs), len(heads), winner, layers, total, records]
    return [first, None, len(layers) - 1, len(heads), 0, layers, 0, 0]
