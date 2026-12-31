"""Walk under all 17 labels with conditional repair and exact branch prices."""

from functools import cache
from itertools import chain
from math import factorial, prod
from time import process_time

from ..fiftyfour.namepolicies import axes, subsets, unrank
from ..fiftyfour.smoothcuts import keys
from ..fiftyseven.rightsets import read
from ..fiftythree._forests import synthesize


def trials():
    table = read("stopwork")
    picks = []
    for j in (41, 16, 34):
        a, b = table["readings"][j]
        picks.append(
            (a, {k for k, u in enumerate(axes()[a]) if tuple(b) in subsets(u)})
        )
    answer = {}
    for i in keys():
        x = unrank(int(i))
        p, q, r = [x[k] in s for k, s in picks]
        answer.setdefault((0 if q else 1) if p else (2 if r else 3), int(i))
        if len(answer) == 4:
            break
    return [answer[i] for i in range(4)], [
        tuple(table["names"][i]) for i in [12, 14, 15, 3]
    ]


@cache
def program(i):
    t = synthesize(unrank(i))
    uses = [0] * 67
    op = {}
    for k, (_, a, b) in enumerate(t["ops"], 19):
        op[k] = abs(a), abs(b)
        for q in op[k]:
            uses[q] |= 1 << k
    for j in t["outputs"]:
        uses[abs(j)] |= 1
    root = sum(1 << j for j in op)

    @cache
    def vertex(M):
        U = [uses[j] & (M | 1) for j in range(1, 67) if not M >> j & 1]
        h = sum(bool(k) for k in U)
        live = sum(k.bit_count() == 1 for k in U)
        arcs = []
        for j, (a, b) in op.items():
            if not M >> j & 1 or M >> a & 1 or M >> b & 1:
                continue
            if (
                h < 17
                or not uses[a] & (M ^ 1 << j | 1)
                or not uses[b] & (M ^ 1 << j | 1)
            ):
                arcs.append(j)
        return h, -live, tuple(arcs)

    @cache
    def viable(M, d):
        return d == 0 or M == 0 or any(viable(M ^ 1 << j, d - 1) for j in vertex(M)[2])

    return vertex, viable, root


def play(i, labels):
    vertex, _, M = program(i)

    def name(j):
        return j if j < 50 else labels[j - 50]

    work = len(vertex(M)[2])
    opening = 0

    @cache
    def check(m, h, s=0):
        nonlocal work, opening
        if not m or not h:
            return True
        arcs = list(vertex(m)[2])
        if s:
            work += len(arcs)
            if s == 4:
                opening = 19 if max(arcs, default=0) >= 50 else 39
            else:
                j = (0, 31, 37, 41)[s]
                arcs.remove(j)
                if check(m ^ 1 << j, h - 1, s + 1):
                    return True
        for j in sorted(arcs, key=name):
            work += not s
            if check(m ^ 1 << j, h - 1):
                return True
        return False

    check(M ^ 1 << 24, 6, 1)
    assert opening and check(M ^ 1 << opening, 6)
    path = [opening]
    M ^= 1 << opening
    while M:
        arcs = vertex(M)[2]
        work += len(arcs)
        j = next(
            j
            for j in sorted(arcs, key=lambda k: (vertex(M ^ 1 << k)[:2], name(k)))
            if check(M ^ 1 << j, 8)
        )
        path.append(j)
        M ^= 1 << j
    return tuple(path), work


@cache
def repair(i, path):
    vertex, _, M = program(i)
    X = M
    raw = [0, 0]
    cost = 0
    for j, k in enumerate(path):
        assert k in vertex(X)[2]
        h = vertex(X)[0]
        if j == 18:
            m = X
            prefix = tuple(raw)
        raw[0] += max(0, h - 14)
        raw[1] += max(0, h - 15)
        X ^= 1 << k

    @cache
    def best(M):
        nonlocal cost
        if not M:
            return 0, 0
        j = 48 - M.bit_count()
        h, _, arcs = vertex(M)
        cost += len(arcs)
        a = max(18, j - 4)
        b = a + 1 if j >= 22 and M >> path[a] & 1 else min(48, j + 5)
        ans = (1000, 1000)
        for k in path[a:b]:
            if k not in arcs:
                continue
            x, y = best(M ^ 1 << k)
            val = (x + max(0, h - 14), y + max(0, h - 15))
            if (sum(val), val) < (sum(ans), ans):
                ans = val
            if sum(ans) == max(0, h - 14) ** 2:
                break
        return ans

    fixed = tuple(a + b for a, b in zip(prefix, best(m), strict=True))
    assert cost <= 2048 and sum(fixed) <= sum(raw)
    return cost, *raw, *fixed


@cache
def extend(rules):
    stars = sorted({x for p in rules for x in p})
    J = {a: j for j, a in enumerate(stars)}
    requires = [0] * len(stars)
    for a, b in rules:
        requires[J[b]] |= 1 << J[a]

    @cache
    def ways(mask):
        if not mask:
            return 1, ()
        count = 0
        order = ()
        for j, a in enumerate(stars):
            if mask >> j & 1 and not requires[j] & mask:
                t, p = ways(mask ^ 1 << j)
                count += t
                if t and not order:
                    order = (a, *p)
        return count, order

    volume, a = ways((1 << len(stars)) - 1)
    if not volume:
        return 0, None
    assigned = {x: r for x, r in zip(a, stars, strict=True)}
    return volume * factorial(17) // factorial(len(stars)), tuple(
        assigned.get(x, x) for x in range(50, 67)
    )


def bucket(i, labels):
    vertex, viable, root = program(i)
    p, w = play(i, labels)
    first = []
    released = []
    paths = []

    def visit(M, rules, path, paid, has):
        if not M:
            v, order = extend(rules)
            q, fee = play(i, order)
            assert q == path
            paths.append([v, order, fee, *repair(i, q), paid, sorted(rules), q])
            return
        arcs = vertex(M)[2]
        order = sorted(arcs, key=lambda j: (vertex(M ^ 1 << j)[:2], j))
        good = []
        for j in order:
            if good and vertex(M ^ 1 << j)[:2] != vertex(M ^ 1 << good[0])[:2]:
                break
            if viable(M ^ 1 << j, 8):
                good.append(j)
                if j < 50:
                    break
        assert good
        if good[0] >= 50 and not has:
            first.append(len(path))
            has = True
        if len(good) > 1:
            released.append([len(path), good])
        for j in good:
            A = rules | frozenset((j, q) for q in good if q != j)
            if extend(A)[0]:
                visit(
                    M ^ 1 << j,
                    A,
                    (*path, j),
                    paid + (len(arcs) - 1 if has and len(path) > first[0] else 0),
                    has,
                )

    visit(root ^ 1 << p[0], frozenset(), p[:1], 0, False)
    assert sum(x[0] for x in paths) == factorial(17)
    assert any(q[-1] == p for q in paths)
    return {
        "key": i,
        "first": first,
        "blocks": released,
        "paths": paths,
        "baseline": [labels, w, *repair(i, p)],
    }


def amount(row, fix):
    _, work, extra, x, y, u, v = row
    return (work + extra, u, v) if fix else (work, x, y)


def run(times, inputs):
    begin = process_time()
    keys, base = trials()
    groups = [bucket(i, z) for i, z in zip(keys, base, strict=True)]
    original = read("movement_walk", 58)
    old = original["control"]
    menus = []
    for k, g in enumerate(groups):
        start = g["baseline"]
        a = amount(start, old[-1][k])
        choices = {}
        for row in [start, *[q[1:8] for q in g["paths"]]]:
            for b in (0, 1):
                y = amount(row, b)
                z = tuple(h - j for h, j in zip(y, a, strict=True))
                choices.setdefault((row[0], z), b)
        menus.append(choices)
    stage = {(frozenset(), 0, 0): [0, [0, 0], 0, 0, [], []]}
    for j, m in enumerate(menus):
        future = {n for a in menus[j + 1 :] for n, _ in a}.difference(base)
        # If an order cannot be reused after this purchase, its name affects
        # the remaining price only through setup already paid. Compare the
        # undiscounted winner at each service pair with all applicable discounts.
        by_name = {}
        cheapest = {}
        for item, mode in m.items():
            n, (w, x, y) = item
            z = 48 * int(n not in base)
            by_name.setdefault(n, []).append((item, mode))
            key = (n if n in future else None, x, y)
            option = ((w + z, z, w, n, mode), item, mode)
            if key not in cheapest or cheapest[key] > option:
                cheapest[key] = option
        regular = [(item, mode) for _, item, mode in cheapest.values()]
        update = {}
        for (used, X, Y), row in stage.items():
            for (n, (w, x, y)), mode in chain(
                regular, *(by_name.get(d, ()) for d in used)
            ):
                setup = 48 * int(n not in base and n not in used)
                k = ((used | {n}) & future, X + x, Y + y)
                cost = [
                    row[0] + w + 1000 * (x + y) + setup,
                    [X + x, Y + y],
                    row[2] + setup,
                    row[3] + w,
                    [*row[4], n],
                    [*row[5], mode],
                ]
                if k not in update or update[k] > cost:
                    update[k] = cost
        stage = update
    rows = list(stage.values())
    minimum = min(rows)
    same = min(row for row in rows if row[1] == [0, 0])
    extra = sum(min(r[8] for r in g["paths"]) for g in groups)
    times["pilots"] = process_time() - begin
    return {
        "groups": groups,
        "prices": [prod(map(len, menus)), minimum, same, len(rows)],
        "baseline": old,
        "bills": [old[0] + 116820 + k[0] for k in (minimum, same)],
        "floor": [
            original["lower"][0] + 2,
            original["lower"][1] + 2 * 116820 + extra,
            extra,
        ],
    }
