"""First-atom trials on hard windows and joint Walsh evaluation on their exact requests."""

from collections import Counter
from itertools import permutations, product
from time import perf_counter

from ..geometry import basis, indices, profile, span
from ..lift import binary, coefficients, support
from ..recovery import SHAPE
from ..search import minimum_recipes
from .matrix import hosts


def requests(terms):
    target = coefficients(SHAPE, terms)
    active = [
        sorted(tuple(indices(x)) for x in span(basis(axis)) if 0 < x.bit_count() <= 2)
        for axis in zip(*map(support, terms))
    ]
    return target, [b for b in product(*active) if any(target[i] for i in cells(b))]


def cells(box):
    return [81 * i + 9 * j + k for i, j, k in product(*box)]


def direct(target, boxes):
    return [
        [
            sum(-target[j] if (i & q).bit_count() % 2 else target[j] for i, j in enumerate(entries))
            for q in range(len(entries))
        ]
        for entries in map(cells, boxes)
    ]


def separate(target, boxes):
    out = []
    for box in boxes:
        row = [target[i] for i in cells(box)]
        step = 1
        while step < len(row):
            for i in range(len(row)):
                if not i & step:
                    a, b = row[i], row[i + step]
                    row[i], row[i + step] = a + b, a - b
            step *= 2
        out.append(row)
    return out


def split(box, order):
    if isinstance(order, dict):
        if volume(box) == 1:
            return ()
        order = order[box]
    axis = next((j for j in reversed(order) if len(box[j]) == 2), None)
    if axis is None:
        return ()
    return tuple(box[:axis] + ((i,),) + box[axis + 1 :] for i in box[axis])


def volume(box):
    return len(box[0]) * len(box[1]) * len(box[2])


class Joint:
    def __init__(self, target, order):
        self.target = target
        self.order = order
        self.memo = {}
        self.adds = 0

    def get(self, box):
        if box in self.memo:
            return self.memo[box]
        halves = split(box, self.order)
        if not halves:
            return [self.target[cells(box)[0]]]
        x, y = map(self.get, halves)
        step = next(i for i, (a, b) in enumerate(zip(*halves)) if a != b)
        stride = 1
        for axis in box[step + 1 :]:
            stride *= len(axis)
        out = []
        for i in range(0, len(x), stride):
            out.extend(x[j] + y[j] for j in range(i, i + stride))
            out.extend(x[j] - y[j] for j in range(i, i + stride))
        self.memo[box] = out
        self.adds += len(out)
        return out

    def change(self, target):
        changed = {i for i, (a, b) in enumerate(zip(self.target, target, strict=True)) if a != b}
        self.target = target
        self.memo = {b: v for b, v in self.memo.items() if changed.isdisjoint(cells(b))}


class Plan:
    """Trace either evaluator on symbolic inputs, then replay just its additions."""

    def __init__(self, boxes, order=None):
        self.ops = []
        ops = self.ops

        class Wire(int):
            def __add__(self, other):
                ops.append((int(self), int(other), False))
                return Wire(728 + len(ops))

            def __sub__(self, other):
                ops.append((int(self), int(other), True))
                return Wire(728 + len(ops))

        leaves = list(map(Wire, range(729)))
        refs = separate(leaves, boxes) if order is None else map(Joint(leaves, order).get, boxes)
        self.outputs = [[int(x) for x in row] for row in refs]

    def execute(self, target):
        if len(target) != 729:
            raise ValueError("expected a 9 by 9 by 9 weight tensor")
        values = list(target)
        for i, j, minus in self.ops:
            values.append(values[i] - values[j] if minus else values[i] + values[j])
        return [[values[i] for i in row] for row in self.outputs]


def adaptive(boxes, priority):
    """Price a request against already purchased boxes, allowing local axis choices."""
    purchased = {}

    def incremental(box):
        size = volume(box)
        if size == 1 or box in purchased:
            return 0, {}
        best = None
        for j in priority:
            if len(box[j]) == 1:
                continue
            children = split(box, (j,))
            # The two subtrees live on disjoint cells. Their new costs add.
            (a, x), (b, y) = map(incremental, children)
            if best is None or size + a + b < best[0]:
                best = size + a + b, {box: (j,), **x, **y}
            if not (a + b):
                break
        return best

    for box in sorted(boxes, key=volume):
        purchased.update(incremental(box)[1])
    return purchased


def predict(boxes, order):
    """Dependency multiplicities prior to arithmetic. Same boxes in all six orders."""
    hits = Counter()

    def descend(box):
        parts = split(box, order)
        if parts:
            hits[box] += 1
            for b in parts:
                descend(b)

    for box in boxes:
        descend(box)
    return dict(
        visits=hits.total(),
        nodes=len(hits),
        pairs=sum(volume(b) * r * (r - 1) // 2 for b, r in hits.items()),
        marginal=sum(volume(b) * r for b, r in hits.items()),
        distinct=sum(map(volume, hits)),
    )


def maximum_only(target, boxes):
    """Streaming witness with an L1 bound. Keep the first absolute maximizer."""
    best = -1
    additions = compares = visited = reads = 0
    for i, box in enumerate(boxes):
        values = [target[j] for j in cells(box)]
        reads += len(values)
        bound = sum(map(abs, values))
        additions += len(values) - 1
        compares += 1
        if bound <= best:
            continue
        row = separate(target, [box])[0]
        visited += 1
        reads += len(row)
        additions += len(row) * (len(row).bit_length() - 1)
        compares += len(row)
        q = max(range(len(row)), key=lambda j: abs(row[j]))
        if abs(row[q]) > best:
            best = abs(row[q])
            winner = i
            atom = attempt(box, row, q)
    return dict(
        winner=winner,
        score=best,
        atom=atom,
        adds=additions,
        compares=compares,
        transformed=visited,
        reads=reads,
    )


def attempt(box, row, q=None):
    if q is None:
        q = max(range(len(row)), key=lambda i: abs(row[i]))
    negative = row[q] < 0
    vectors = []
    for axis in reversed(box):
        v = [0] * 9
        v[axis[0]] = 1
        if len(axis) == 2:
            v[axis[1]] = 1 - 2 * (q & 1)
            q >>= 1
        vectors.append(tuple(v))
    vectors.reverse()
    if negative:
        vectors[0] = tuple(-x for x in vectors[0])
    return tuple(vectors)


def panel(terms, times):
    def measure(name, f):
        t = perf_counter()
        x = f()
        times[name] += perf_counter() - t
        return x

    target, boxes = requests(terms)
    rows = measure("direct", lambda: direct(target, boxes))
    if measure("butterflies", lambda: separate(target, boxes)) != rows:
        raise ArithmeticError("butterfly")
    if not rows:
        raise ArithmeticError("empty trial")
    total = sum(map(len, rows))
    separate_cost = sum(len(r) * (len(r).bit_length() - 1) for r in rows)

    # Global maximum absolute coefficient, ties in request order.
    def maximum():
        return max(range(len(rows)), key=lambda i: max(map(abs, rows[i])))

    winner = measure("maximum", maximum)
    atom = attempt(boxes[winner], rows[winner])
    score = max(map(abs, rows[winner]))
    check = measure("maximum_only", lambda: maximum_only(target, boxes))
    if (check.pop("winner"), check.pop("score"), check.pop("atom")) != (winner, score, atom):
        raise ArithmeticError("wrong maximum")
    delta = coefficients(SHAPE, [atom])
    if sum(a * b for a, b in zip(target, delta)) != score:
        raise ArithmeticError("wrong witness")
    rest = tuple(a - b for a, b in zip(target, delta))
    bound = profile(SHAPE, binary(rest)).lower
    if (
        bound <= len(terms) - 2
        and next(minimum_recipes(SHAPE, binary(rest), len(terms) - 2), None) is not None
    ):
        raise ArithmeticError("shortened window")
    options = []
    for order in permutations(range(3)):
        feat = measure("prediction", lambda: predict(boxes, order))
        joint = Joint(target, order)
        mid = len(boxes) // 2
        left = measure("joint", lambda: list(map(joint.get, boxes[:mid])))
        prefix = joint.adds
        right = measure("joint", lambda: list(map(joint.get, boxes[mid:])))
        if (
            left + right != rows
            or joint.adds != feat["distinct"]
            or feat["marginal"] != separate_cost
        ):
            raise ArithmeticError("wrong price or values")
        fresh = Joint(target, order)
        list(map(fresh.get, boxes[mid:]))
        options.append(
            dict(
                order=order, **feat, first=prefix, second=fresh.adds, increment=joint.adds - prefix
            )
        )
    best = min(options, key=lambda o: o["distinct"])
    pair = max(options, key=lambda o: o["pairs"])
    for label, order, count in (
        ("independent", None, separate_cost),
        ("shared", best["order"], best["distinct"]),
    ):
        plan = measure("build_" + label, lambda: Plan(boxes, order))
        if len(plan.ops) != count:
            raise ArithmeticError("tracing changed arithmetic")
        if measure("execute_" + label, lambda: plan.execute(target)) != rows:
            raise ArithmeticError("invalid scalar plan")
        if plan.execute(rest) != separate(rest, boxes):
            raise ArithmeticError("stale plan")
    policy = measure("adaptive", lambda: adaptive(boxes, best["order"][::-1]))
    local = measure("build_local", lambda: Plan(boxes, policy))
    if measure("execute_local", lambda: local.execute(target)) != rows or len(local.ops) != sum(
        map(volume, policy)
    ):
        raise ArithmeticError("wrong local schedule")
    lower = total - sum(len(row) == 1 for row in rows)
    if len(local.ops) < lower:
        raise ArithmeticError("output count lower bound")
    joint = Joint(target, best["order"])
    measure("best_replay", lambda: list(map(joint.get, boxes)))

    def update():
        joint.change(rest)
        return list(map(joint.get, boxes))

    if measure("update", update) != separate(rest, boxes):
        raise ArithmeticError("wrong update")
    return dict(
        max_only=check,
        lower=lower,
        local=len(local.ops),
        hybrid=min(len(local.ops), best["distinct"]),
        boxes=len(boxes),
        outputs=total,
        direct=sum(len(r) * (len(r) - 1) for r in rows),
        independent=separate_cost,
        best=best["distinct"],
        fixed=options[0]["distinct"],
        pair=pair["distinct"],
        orders=options,
        atom=atom,
        score=score,
        lower_after=bound,
        blocked=bound > len(terms) - 2,
        changed=joint.adds - best["distinct"],
    )


def run(cache, windows, times):
    out = []
    charges = Counter()
    for name, h in hosts(cache):
        for k in (7, 8):
            w = windows[name]["windows"]
            for row in w[k if k in w else str(k)]["examples"]:
                slots = row["slots"]
                out.append(dict(host=name, slots=slots, **panel([h[i] for i in slots], charges)))
    times.update(charges)
    keys = "boxes outputs direct independent best fixed pair changed lower local hybrid".split()
    return dict(
        totals={k: sum(r[k] for r in out) for k in keys},
        max_only={k: sum(r["max_only"][k] for r in out) for k in out[0]["max_only"]},
        pair_optimal=sum(r["best"] == r["pair"] for r in out),
        blocked=sum(r["blocked"] for r in out),
        trials=out,
    )
