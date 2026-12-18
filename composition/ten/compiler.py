"""Expose alternative tree residuals, then buy intermediate forms jointly."""

import json
from itertools import combinations, product
from time import perf_counter

from ..campaign9 import ARCHIVE
from ..eight.corrections import variants
from ..seven import forest as f
from ..six.overlap import library, optimize_alphabet

CAP = 200000


def alternatives(forest, form):
    """Enumerate all ternary state assignments within one of minimum cost."""
    uncovered = set(range(len(form)))
    groups = []

    def terms(wire, delta):
        return (wire if delta > 0 else tuple(-x for x in wire),) * abs(delta)

    def letter(i):
        return tuple(int(i == j) for j in range(len(form)))

    for pos, tree, z in forest:
        uncovered.difference_update(pos)

        def walk(t, parent):
            if isinstance(t, int):
                yield terms(letter(pos[t]), form[pos[t]] - f.sign(t, z) * parent)
                return
            root = [0] * len(form)
            for i in leaves(t):
                root[pos[i]] = f.sign(i, z)
            for state in (-1, 0, 1):
                parts = terms(tuple(root), state - parent)
                for a, b in product(walk(t[0], state), walk(t[1], state)):
                    yield parts + a + b

        def leaves(t):
            if isinstance(t, int):
                yield t
            else:
                for s in t:
                    yield from leaves(s)

        opts = list(walk(tree, 0))
        best = min(map(len, opts))
        groups.append([(len(x) - best, x) for x in opts if len(x) <= best + 1])
    fixed = sum((terms(letter(j), form[j]) for j in sorted(uncovered)), ())
    for option in product(*groups):
        slack = sum(d for d, _ in option)
        if slack <= 1:
            parts = fixed + sum((x for d, x in option), ())
            if tuple(map(sum, zip(*parts))) != form:
                raise ArithmeticError("residual")
            yield slack, parts


def stage(rows, axis, old):
    base = f.Circuit(0, old["one"]["gates"], old["one"]["outputs"])
    wires = f.trace(base, rows)
    if any(max(map(abs, v)) > 1 for v in wires):
        raise ArithmeticError("alphabet")
    seen = set(map(f.orient, wires))
    extras = [set(), set()]
    counts = [0, 0]
    forms = sorted(set(map(f.orient, rows)))
    for form in forms:
        for slack, terms in alternatives(old["forest_one"], form):
            counts[slack] += 1
            for a, b in combinations(terms, 2):
                v = tuple(x + y for x, y in zip(a, b))
                if max(map(abs, v)) == 1:
                    extras[slack].add(f.orient(v))
    result = dict(expressions=counts, forms=len(forms), previous=old["one"]["after"])
    initial = seen.copy()
    reference = set(library(rows))
    for label, more in zip(("rewire", "ties", "joint"), [set(), *extras]):
        seen.update(more)
        alphabet = sorted(seen, key=lambda x: (sum(map(abs, x)), x))
        r = optimize_alphabet(rows, alphabet, base, CAP)
        used = set(map(f.orient, r.pop("wires")))
        r.update(
            after=r["reversed"] if axis == 2 else len(r["gates"]),
            new=sorted(used - initial),
            outside=sorted(used - reference),
        )
        if used - seen:
            raise ArithmeticError("unavailable form")
        result[label] = r
    return result


def run(times, inputs):
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    out = {}
    work = [(name, h) for name, h in variants()]
    for name, h in sorted(work, key=lambda z: not z[0].startswith("oh-kim")):
        start = perf_counter()
        old = panel[name]
        stages = [None] * 3
        for axis in (2, 0, 1):
            rows = tuple(zip(*h))[axis]
            stages[axis] = stage(rows, axis, old["stages"][axis])
        cost = {k: f.verify([s[k] for s in stages]) for k in ("rewire", "ties", "joint")}
        out[name] = dict(previous=old["one"], reference=old["dag"], **cost, stages=stages)
        times[name] = perf_counter() - start
    return out
