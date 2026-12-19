"""Price edits after merging the full signed alphabet with forest alternatives."""

import json
from functools import lru_cache
from itertools import combinations
from time import perf_counter

from ..campaign9 import ARCHIVE as NINE
from ..campaign10 import ARCHIVE as TEN
from ..cancellation import compile_rows
from ..steering import flips
from ..ten.compiler import alternatives, f, library, optimize_alphabet, variants


def alphabet(rows, forest):
    ref = set(library(rows))
    options = set(ref)
    for form in sorted(set(map(f.orient, rows))):
        for _, terms in alternatives(forest, form):
            for a, b in combinations(terms, 2):
                v = tuple(x + y for x, y in zip(a, b))
                if max(map(abs, v)) == 1:
                    options.add(f.orient(v))
    return ref, options


def solve(rows, axis, options, ban=None):
    vectors = sorted(options - {ban}, key=lambda v: (sum(map(abs, v)), v))
    base = compile_rows(rows)[0]
    if ban and ban in map(f.orient, f.trace(base, rows)):
        # No incumbent. Any live acyclic assembly needs fewer gates than
        # there are forms, since inputs do not require gates.
        base = f.Circuit(0, ((1, 2),) * len(vectors), ())
    result = optimize_alphabet(rows, vectors, base, 1000000)
    used = set(map(f.orient, result.pop("wires")))
    if not used <= set(vectors):
        raise ArithmeticError("illegal incumbent")
    result["after"] = result["reversed"] if axis == 2 else len(result["gates"])
    return result, used


def stage(rows, axis, forest, incumbent=None, ablate=False):
    ref, options = alphabet(rows, forest)
    if incumbent:
        c = f.Circuit(0, incumbent["gates"], incumbent["outputs"])
        options.update(map(f.orient, f.trace(c, rows)))
    r, used = solve(rows, axis, options)
    r["outside"] = sorted(used - ref)
    if ablate:
        optional = used - set(map(f.orient, rows))
        r["forbid"] = []
        for v in sorted(optional):
            if sum(map(abs, v)) > 1:
                alt, _ = solve(rows, axis, options, v)
                gap = alt["after"] - r["after"]
                if gap < 0:
                    raise ArithmeticError("nonoptimal")
                r["forbid"].append([v, gap])
    return r


def run(times, inputs):
    prev = json.loads((NINE / "compiler.json").read_text())
    ten = json.loads((TEN / "compiler.json").read_text())
    report = {}
    for name, host in sorted(variants(), key=lambda p: p[0] != "smirnov-2"):
        start = perf_counter()
        forests = [s["forest_one"] for s in prev[name]["stages"]]
        old = ten[name]
        stages = [
            stage(rows, i, forests[i], prev[name]["stages"][i]["one"], True)
            for i, rows in enumerate(zip(*host))
        ]
        price = f.verify(stages)
        if price > min(old["reference"], old["joint"]):
            raise ArithmeticError("lost program")
        base_rows = list(zip(*host))

        @lru_cache(None)
        def edited(rows, axis):
            if rows == base_rows[axis]:
                return stages[axis]
            return stage(rows, axis, forests[axis])

        @lru_cache(None)
        def signed(rows, axis):
            return solve(rows, axis, set(library(rows)))[0]

        trials = []
        controls = []
        win = None
        for pair, trial in flips(host):
            edited_stages = [edited(rows, axis) for axis, rows in enumerate(zip(*trial))]
            cost = f.verify(edited_stages)
            controls.append(f.verify([signed(rows, i) for i, rows in enumerate(zip(*trial))]))
            if cost > controls[-1]:
                raise ArithmeticError("lost signed solution")
            trials.append([pair, [trial[j] for j in pair], cost])
            if win is None or cost < win["price"]:
                win = dict(index=len(trials) - 1, price=cost, stages=edited_stages)
        if win and win["price"] < price:
            trial = list(flips(host))[win["index"]][1]
            win["stages"] = [
                s if "forbid" in s else stage(rows, i, forests[i], ablate=True)
                for i, (s, rows) in enumerate(zip(win["stages"], zip(*trial)))
            ]
            if f.verify(win["stages"]) != win["price"]:
                raise ArithmeticError("ablation")
        report[name] = dict(
            signed=old["reference"],
            previous=old["joint"],
            price=price,
            stages=stages,
            edits=trials,
            edit_signed=controls,
            best_edit=win,
        )
        times[name] = perf_counter() - start
    return report
