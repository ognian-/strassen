"""Two more binary digits and all pairs of movable cuts on the unequal fibres."""

import json
from collections import Counter
from itertools import combinations

from ..campaign22 import ARCHIVE
from ..twentytwo.lifts import b, c, moving


def tower(recipe, target, fixed):
    gens = [c.representatives(c.SHAPE, recipe)]
    lives = [1]
    trace = []
    for level in range(1, 5):
        nxt = []
        fail = Counter()
        for row in gens:
            s = c.digit(c.SHAPE, row, target, precision=level, fixed=fixed)
            assert s.verify(c.SHAPE, row, target)
            if s.dual is not None:
                fail[tuple(sorted(s.dual))] += 1
                continue
            origin, ds = c._normalize(s, recipe)
            for x in c.span(ds):
                after = s.change(row, dict.fromkeys(c.indices(origin ^ x), 1))
                assert all(
                    not ((a - b) % (2 ** (level + 1)))
                    for a, b in zip(c.replay(c.SHAPE, after), target)
                )
                nxt.append(after)
        trace.append(sorted(fail.items()))
        gens = nxt
        lives.append(len(gens))
    return dict(counts=lives, duals=trace, witness=gens[0] if gens else None)


def overlaps(data):
    cols, w, e = b.data(data)
    r = data["reading"]
    out = []
    for i, j in combinations([i for i, a in enumerate(w) if len(a) == 18], 2):
        cuts = []
        for k in (i, j):
            cs = [
                1 << l
                for l in range(64)
                if b.dot(1 << l, w[k]) not in (0, b.dot(r, w[k]))
            ]
            cuts.append([cs[0], cs[-1]])
        for x in cuts[0]:
            for y in cuts[1]:
                new = [list(a) for a in cols]
                new[i].append(x)
                new[j].append(y)
                spaces = [b.t.kernel(a) for a in new]
                edges = {(p, q): b.t.kernel(new[p] + new[q]) for p, q in e}
                assert len(spaces[i]) == len(spaces[j]) == 17
                best = None
                trials = []
                for seed in range(2300, 2324):
                    candidate = moving(spaces, edges, r, seed)
                    if candidate is None:
                        continue
                    a, z = candidate
                    assert z["bound"] <= z["loss"] <= z["before"]
                    trials.append([seed, z["before"], z["loss"]])
                    if best is None or z["loss"] < best["loss"]:
                        best = dict(seed=seed, projection=a["projection"], **z)
                out.append(
                    dict(
                        ids=[i, j],
                        cuts=[x, y],
                        dimensions=list(map(len, edges.values())),
                        hits=trials,
                        best=best,
                    )
                )
    return out


def run(times, inputs):
    panel = json.loads((ARCHIVE / "lifts.json").read_text())
    cases = {}
    for key in ["no_second", "presentation"]:
        t = panel["products"]["cases"][key]
        recipes = [tuple(map(tuple, z)) for z in t["recipes"]]
        target = c.bits(c.SHAPE, t["tensor"])
        tests = []
        for i, fixed in enumerate([True, False]):
            block = [tower(r, target, fixed) for r in recipes]
            for z, old in zip(block, t["traces"][i], strict=True):
                assert z["counts"][1] == old["count"]
                assert sum(n for _, n in z["duals"][1]) + old["next"] == old["count"]
            tests.append(block)
        cases[t["trial"]] = tests
    raw = json.loads((b.TEN / "transport.json").read_text())
    return dict(digits=cases, cuts={k: overlaps(raw[k]) for k in ("2", "9")})
