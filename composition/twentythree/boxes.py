"""One-wire slides on the Walsh programs and literal clade additions of XXIII."""

import json
from collections import Counter
from itertools import product
from time import perf_counter

from ..lift import coefficients
from ..recovery import SHAPE
from ..twentytwo.boxes import Cache, b
from .targets import compile_path
from .walsh import circuits


def wires(program):
    # Four units per one in the original basis. Keep each denominator exact.
    lines = [None] + [tuple(4 * int(i == j) for j in range(16)) for i in range(16)]

    def read(i):
        return lines[i] if i > 0 else tuple(-x for x in lines[-i])

    for i, j, k in program["ops"]:
        u = read(i)
        if k < 0:
            assert all(x % (1 << -k) == 0 for x in u)
            v = tuple(x >> -k for x in u)
        elif k:
            v = tuple(x << k for x in u)
        else:
            v = tuple(x + y for x, y in zip(u, read(j)))
        lines.append(v)
    for i, j in enumerate(program["outputs"]):
        assert read(j) == tuple(4 * (-1) ** ((i & k).bit_count() % 2) for k in range(16))
    return lines[17:]


def streams(inputs):
    for name, p in circuits().items():
        yield name, wires(p)
    for face in json.loads((inputs / "rotations.json").read_text()):
        for mask, cost, path in face["subsets"]:
            if mask not in (1, 2, 4, 8, 15):
                continue
            i = (mask & -mask).bit_length() - 1
            nodes, _, live = compile_path(face["graphs"][i], path)
            # Include the 15 clade additions (the last is the full root).
            clades = [tuple(2 * (s >> h & 1) for h in range(16)) for s, _, _ in nodes]
            yield f"{face['z']}/{mask}", clades + [live[y] for x, y, m in path]


def parts(n, step):
    return sorted([(i,) for i in range(n)] + [(i, i + 1) for i in range(0, n - 1, step)])


BOXES = list(product(parts(9, 1), parts(2, 1), parts(8, 2)))
CELLS = [b.cells(s) for s in BOXES]


def requests(rows):
    assert len(rows) == 9
    target = [0] * 729
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            target[81 * i + 9 * (j // 8) + j % 8] = v
    return target, [s for s, cells in zip(BOXES, CELLS) if any(target[i] for i in cells)]


class Ring(Cache):
    """Keep row addresses modulo nine. Restore all logical signs and tie order."""

    def query_at(self, start, boxes, target):
        if not boxes:
            raise ValueError("empty box query")
        shifted = target[-81 * (start % 9) :] + target[: -81 * (start % 9)]
        rename = {}
        for i, (axis, b0, b1) in enumerate(boxes):
            rows = tuple((a + start) % 9 for a in axis)
            key = tuple(sorted(rows)), b0, b1
            rename[key] = (i, rows != key[0])
        assert len(rename) == len(boxes)
        paid = self.edit(list(rename), shifted)
        paid["addresses"] += len(rename)
        paid["reversed"] += sum(x for i, x in rename.values())

        def restore(row, inv):
            if not inv:
                return row
            half = len(row) // 2
            paid["negations"] += half
            return row[:half] + [-x for x in row[half:]]

        if self.full:
            j = self.joint
            j.target, j.memo, j.adds = shifted, self.cache, 0
            values = [restore(j.get(key), inv) for key, (i, inv) in rename.items()]
            paid["adds"] += j.adds
            return paid, values
        hot = self.last if self.last in rename else None
        best, winner = -1, len(boxes)
        for key in ([hot] if hot else []) + [k for k in rename if k != hot]:
            i, inv = rename[key]
            if key not in self.cache:
                r = [shifted[i] for i in b.cells(key)]
                self.cache[key] = (sum(map(abs, r)), None)
                paid.update(adds=len(r) - 1, reads=len(r))
            cap, row = self.cache[key]
            paid["bound_tests"] += 1
            if cap < best or (cap == best and i >= winner):
                continue
            if row is None:
                row = b.separate(shifted, [key])[0]
                self.cache[key] = (cap, row)
                paid.update(
                    adds=len(row) * (len(row).bit_length() - 1), reads=len(row), transformed=1
                )
            score = max(map(abs, row))
            paid["coeff_tests"] += len(row)
            if score > best or score == best and i < winner:
                chosen, winner, best, atom = key, i, score, b.attempt(boxes[i], restore(row, inv))
        self.last = chosen
        return paid, (boxes[winner], best, atom)


def run(times, inputs):
    logs = []
    total = Counter()

    def timed(name, fn, *args):
        t = perf_counter()
        ans = fn(*args)
        times[name] = times.get(name, 0) + perf_counter() - t
        return ans

    for name, rows in streams(inputs):
        full, top, ring, mx = Cache(True), Cache(False), Ring(True), Ring(False)
        counts = {k: Counter() for k in ("full", "maximum", "ring", "ring_max", "cold")}
        answers = []
        for start in range(len(rows) - 8):
            target, boxes = timed("requests", requests, rows[start : start + 9])
            vals = timed("direct", b.direct, target, boxes)
            plan = timed("build", b.Plan, boxes, (0, 1, 2))
            assert vals == timed("cold_full", plan.execute, target)
            cold = timed("cold_max", b.maximum_only, target, boxes)
            i = max(range(len(vals)), key=lambda i: max(map(abs, vals[i])))
            j = max(range(len(vals[i])), key=lambda j: abs(vals[i][j]))
            score = abs(vals[i][j])
            atom = b.attempt(boxes[i], vals[i], j)
            assert (cold.pop("winner"), cold.pop("score"), cold.pop("atom")) == (i, score, atom)
            assert sum(x * y for x, y in zip(target, coefficients(SHAPE, [atom]))) == score
            ties = sum(abs(x) == score for row in vals for x in row)
            cold["full"] = len(plan.ops)
            cold["coefficients"] = sum(map(len, vals))
            cold["requested"] = len(boxes)
            counts["cold"].update(cold)
            changes = []
            for key, engine in zip(counts, (full, top, ring, mx)):
                if isinstance(engine, Ring):
                    paid, out = timed(key, engine.query_at, start, boxes, target)
                else:
                    paid, out = timed(key, engine.query, boxes, target)
                assert out == (vals if engine.full else (boxes[i], score, atom))
                counts[key].update(paid)
                changes.append(paid["adds"])
            answers.append([i, j, boxes[i], score, ties, len(boxes), changes])
            total["ties"] += ties > 1
            total["windows"] += 1
        logs.append(dict(name=name, wire_count=len(rows), answers=answers, counts=counts))
    return dict(total=total, streams=logs)
