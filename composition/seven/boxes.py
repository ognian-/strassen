"""Shared transforms and a lazy, invalidated maximum index on fixed requests."""

import json
from collections import Counter
from itertools import permutations

from ..six import boxes as b
from ..six.yields import timeit
from .windows import SHAPE, coefficients, originals


class Maximum:
    """The absolute maximum is at most the sum of absolute input weights."""

    def __init__(self, boxes):
        self.items = [b.cells(box) for box in boxes]
        self.incidence = [[] for _ in range(729)]
        for i, row in enumerate(self.items):
            for j in row:
                self.incidence[j].append(i)
        self.old = None
        self.bounds = [0] * len(boxes)
        self.cached = {}
        self.last = 0

    def query(self, target, boxes):
        work = Counter()
        if self.old is None:
            dirty = set(range(len(boxes)))
        else:
            dirty = {
                i
                for j, (x, y) in enumerate(zip(self.old, target, strict=True))
                if x != y
                for i in self.incidence[j]
            }
            work["weight_tests"] += len(target)
        for i in dirty:
            row = self.items[i]
            self.bounds[i] = sum(abs(target[j]) for j in row)
            work["reads"] += len(row)
            work["adds"] += len(row) - 1
            self.cached.pop(i, None)
        self.old = tuple(target)
        work["dirty"] = len(dirty)
        best, winner = -1, self.last
        for i in [self.last] + [i for i in range(len(boxes)) if i != self.last]:
            work["bound_tests"] += 1
            if (self.bounds[i], -i) <= (best, -winner):
                continue
            if i not in self.cached:
                row = b.separate(target, [boxes[i]])[0]
                self.cached[i] = (max(map(abs, row)), b.attempt(boxes[i], row))
                work["reads"] += len(row)
                work["adds"] += len(row) * (len(row).bit_length() - 1)
                work["transformed"] += 1
                work["entries"] += len(row)
            score, atom = self.cached[i]
            if (score, -i) > (best, -winner):
                best, winner = score, i
        self.last = winner
        return dict(winner=winner, score=best, atom=self.cached[winner][1], **work)


def panel(terms, timer):
    def measure(name, f):
        return timeit(timer, name, f)

    target, boxes = b.requests(terms)
    order = measure(
        "global", lambda: min(permutations(range(3)), key=lambda o: b.predict(boxes, o)["distinct"])
    )
    independent = measure("independent", lambda: b.Plan(boxes))
    shared = measure("shared", lambda: b.Plan(boxes, order))

    def build():
        return b.Plan(boxes, b.adaptive(boxes, order[::-1]))

    local = measure("local", build)
    index = measure("index", lambda: Maximum(boxes))
    history = []
    for step in range(6):
        val = measure("full_reused", lambda: local.execute(target))
        if not step:
            if independent.execute(target) != val or b.direct(target, boxes) != val:
                raise ArithmeticError("direct")
        if b.separate(target, boxes) != val or shared.execute(target) != val:
            raise ArithmeticError("wrong full")
        if step and measure("full_rebuilt", lambda: build().execute(target)) != val:
            raise ArithmeticError("stale plan")
        cold = measure("stream", lambda: b.maximum_only(target, boxes))
        warm = measure("indexed", lambda: index.query(target, boxes))
        i = max(range(len(boxes)), key=lambda j: max(map(abs, val[j])))
        score = max(map(abs, val[i]))
        atom = b.attempt(boxes[i], val[i])
        for r in cold, warm:
            if (r.pop("winner"), r.pop("score"), r.pop("atom")) != (i, score, atom):
                raise ArithmeticError("maximum or tie")
        delta = coefficients(SHAPE, [atom])
        if sum(x * y for x, y in zip(delta, target)) != score:
            raise ArithmeticError("wrong sign")
        history.append(dict(winner=i, score=score, atom=atom, cold=cold, warm=warm))
        target = tuple(x - y for x, y in zip(target, delta))
    return dict(
        requests=len(boxes),
        order=order,
        independent=len(independent.ops),
        shared=len(shared.ops),
        local=len(local.ops),
        index_entries=sum(map(len, index.items)),
        updates=history,
    )


def run(inputs, times):
    data = json.loads((inputs / "matrix.json").read_text())
    out = []
    timer = Counter()
    for name, h in originals():
        masks = data[name]["original"]["extensions"]
        for m in (masks[0], masks[len(masks) // 2], masks[-1]):
            terms = tuple(r for i, r in enumerate(h) if m >> i & 1)
            out.append(dict(host=name, mask=m, **panel(terms, timer)))
    times.update(timer)
    return out
