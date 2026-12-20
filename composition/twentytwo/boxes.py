"""Moving matrix windows. Keep exact subtransform values and a separate maximum index."""

import json
from collections import Counter
from time import perf_counter

from ..lift import coefficients
from ..recovery import SHAPE, TARGET
from ..seven.windows import originals
from ..six import boxes as b


def program_atoms(program):
    """Expand actual program wires and transpose the output stage onto product slots."""
    n = program["products"]
    wires = [()] + [tuple(int(i == j) for j in range(18 + n)) for i in range(18)]
    pairs = []

    def read(i):
        return wires[i] if i > 0 else tuple(-v for v in wires[-i])

    for op, u, v in program["ops"]:
        x, y = read(u), read(v)
        if op == "+":
            z = tuple(a + d for a, d in zip(x, y, strict=True))
        else:
            assert op == "*" and not any(x[9:] + y[:9] + y[18:])
            z = tuple(int(i == 18 + len(pairs)) for i in range(18 + n))
            pairs.append((x[:9], y[9:18]))
        wires.append(z)
    outputs = [read(i) for i in program["outputs"]]
    assert len(pairs) == n and all(not any(r[:18]) for r in outputs)
    host = [(*p, tuple(r[k + 18] for r in outputs)) for k, p in enumerate(pairs)]
    assert coefficients(SHAPE, host) == TARGET
    return tuple(host)


def streams(inputs):
    archive = inputs.parent / "campaign21"
    rows = json.loads((archive / "matrix.json").read_text())["windows"]
    for name, host in originals():
        windows = rows[name]
        for k in (0, len(windows) // 2, len(windows) - 1):
            mask = windows[k][0]
            assert mask.bit_count() == 15
            yield name, mask, host
    host = program_atoms(json.loads((archive / "compiler.json").read_text())["program"])
    yield "compiler", (1 << len(host)) - 1, host


class Cache:
    """Inverse incidences of current requests, including dependencies in full mode."""

    def __init__(self, full):
        self.full = full
        self.incidence = [set() for _ in range(729)]
        self.keys = set()
        self.target = None
        self.cache = {}
        self.last = None
        self.joint = b.Joint(None, (0, 1, 2))

    def edit(self, boxes, target):
        now = set(boxes)
        paid = Counter(scanned=len(boxes))

        def include(box):
            paid["dependencies"] += 1
            if box not in now:
                now.add(box)
                for child in b.split(box, self.joint.order):
                    include(child)

        if self.full:
            now.clear()
            for box in boxes:
                include(box)
        paid["compared_keys"] += len(now) + len(self.keys)
        for box in self.keys - now:
            self.cache.pop(box, None)
            for i in b.cells(box):
                self.incidence[i].remove(box)
                paid["erased"] += 1
        dirty = set()
        if self.target is not None:
            for i, (x, y) in enumerate(zip(self.target, target, strict=True)):
                paid["compared_weights"] += 1
                if x != y:
                    dirty.update(self.incidence[i])
                    paid["visited"] += len(self.incidence[i])
        for box in dirty:
            self.cache.pop(box, None)
        for box in now - self.keys:
            for i in b.cells(box):
                self.incidence[i].add(box)
                paid["inserted"] += 1
        self.keys, self.target = now, target
        paid["dirty"] += len(dirty)
        paid["resident"] += sum(map(len, self.incidence))
        return paid

    def query(self, boxes, target):
        paid = self.edit(boxes, target)
        if self.full:
            j = self.joint
            j.target, j.memo, j.adds = target, self.cache, 0
            values = [j.get(box) for box in boxes]
            paid["adds"] += j.adds
            return paid, values

        hot = self.last if self.last in self.keys else None
        if not boxes:
            raise ValueError("empty box query")
        winner, atom = None, None
        best = -1
        for box in ([hot] if hot else []) + [x for x in boxes if x != hot]:
            if box not in self.cache:
                r = [target[i] for i in b.cells(box)]
                self.cache[box] = (sum(map(abs, r)), None)
                paid.update(adds=len(r) - 1, reads=len(r))
            bound, row = self.cache[box]
            paid["bound_tests"] += 1
            if bound < best or bound == best and box >= winner:
                continue
            if row is None:
                row = b.separate(target, [box])[0]
                self.cache[box] = (bound, row)
                paid.update(adds=len(row) * (len(row).bit_length() - 1), reads=len(row), transformed=1)
            score = max(map(abs, row))
            paid["coeff_tests"] += len(row)
            if score > best or score == best and box < winner:
                winner, best, atom = box, score, b.attempt(box, row)
        self.last = winner
        return paid, (winner, best, atom)


def run(times, inputs):
    durations = Counter()

    def timed(name, f):
        t = perf_counter()
        result = f()
        durations[name] += perf_counter() - t
        return result

    data = []
    for name, mask, host in streams(inputs):
        full, maximum = Cache(True), Cache(False)
        slots = [j for j in range(len(host)) if mask >> j & 1]
        rows = []
        first = None
        frozen = None
        for start in range(len(slots) - 8):
            ids = slots[start:start + 9]
            target, boxes = timed("requests", lambda: b.requests([host[i] for i in ids]))
            assert sorted(set(boxes)) == boxes
            if first is None:
                first = set(boxes)
                frozen = timed("freeze", lambda: b.Plan(boxes, (0, 1, 2)))
            value = timed("direct", lambda: b.direct(target, boxes))
            plan = timed("build", lambda: b.Plan(boxes, (0, 1, 2)))
            assert timed("fresh", lambda: plan.execute(target)) == value
            fixed = dict(zip(sorted(first), timed("fixed", lambda: frozen.execute(target)), strict=True))
            assert all(fixed.get(box, r) == r for box, r in zip(boxes, value, strict=True))
            f, outputs = timed("full", lambda: full.query(boxes, target))
            assert value == outputs
            cold = timed("cold", lambda: b.maximum_only(target, boxes))
            m, result = timed("maximum", lambda: maximum.query(boxes, target))
            i = max(range(len(boxes)), key=lambda k: max(map(abs, value[k])))
            q = max(range(len(value[i])), key=lambda k: abs(value[i][k]))
            atom = b.attempt(boxes[i], value[i], q)
            score = abs(value[i][q])
            assert result == (boxes[i], score, atom)
            assert (cold.pop("winner"), cold.pop("score"), cold.pop("atom")) == (i, score, atom)
            assert sum(x * y for x, y in zip(target, coefficients(SHAPE, [atom]))) == score
            f["cold"] = len(plan.ops)
            f["fixed"] = len(frozen.ops)
            f["independent"] = sum(len(r) * (len(r).bit_length() - 1) for r in value)
            rows.append(dict(start=start, n=len(boxes), missing=len(set(boxes)-first),
                             winner=[i, q, score, boxes[i], atom], fixed_contains=boxes[i] in first,
                             full=f, cold=cold, maximum=m))
        data.append(dict(name=name, mask=mask, rows=rows))
    times.update(durations)
    return data
