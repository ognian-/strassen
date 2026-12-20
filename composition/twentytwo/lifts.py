"""Generate second-digit obstructions from binary product sums and move the projection."""

import json
from collections import Counter
from random import Random

from ..six import contact as c
from ..twelve.transport import retract
from .transport import b


def extensions(r, target, fixed):
    base = c.representatives(c.SHAPE, r)
    s = c.digit(c.SHAPE, base, target, fixed=fixed)
    assert s.verify(c.SHAPE, base, target)
    if s.dual:
        return dict(obstruction=sorted(s.dual), count=0, next=0)
    origin, ds = c._normalize(s, r)
    count = 0
    yes = []
    no = []
    for x in c.span(ds):
        terms = s.change(base, dict.fromkeys(c.indices(origin ^ x), 1))
        q = c.digit(c.SHAPE, terms, target, precision=2, fixed=fixed)
        assert q.verify(c.SHAPE, terms, target)
        count += 1
        if q.dual:
            no.append([x, sorted(q.dual)])
        else:
            yes.append([x, sorted(q.correction)])
    return dict(count=count, next=len(yes), duals=no, images=yes)


def products():
    rng = Random(22042)
    stats = Counter()
    certs = {}
    for trial in range(1536):
        seed = tuple(tuple(rng.randrange(1, 16) for _ in c.SHAPE) for _ in range(5))
        v = c.evaluate(c.SHAPE, seed)
        if any(len(c.basis(r)) != 4 for r in c.unfold(c.SHAPE, v)):
            continue
        stats["concise"] += 1
        recipes = tuple(c.minimum_recipes(c.SHAPE, v, 5))
        if not 2 <= len(recipes) <= 12 or len(recipes[0]) != 5:
            continue
        target = c.bits(c.SHAPE, v)
        if any(
            len(c.digit(c.SHAPE, c.representatives(c.SHAPE, r), target).kernel) > 14
            for r in recipes
        ):
            continue
        stats["retained"] += 1
        traces = [[extensions(r, target, fixed) for r in recipes] for fixed in [True, False]]
        counts = [[sum(t[k] for t in s) for k in ["count", "next"]] for s in traces]
        (x, y), (a, z) = counts
        reason = "no_first" if not a else "no_second" if not z else "move" if not y else "both"
        stats[reason] += 1
        names = [reason]
        if z and min(t["next"] for t in traces[1]) == 0:
            names.append("presentation")
        for name in names:
            if name not in certs:
                certs[name] = dict(
                    trial=trial, seed=seed, tensor=v, recipes=recipes, traces=traces, counts=counts
                )
    return dict(stats=dict(stats), cases=certs)


def moving(w, e, r, seed):
    # Fast rejection while searching through projections. Replay every
    # successful basis with XI's original greedy right inverse.
    rng = Random(seed)
    t = b.t
    n = 17
    P = [r]
    bases = [t.basis([b.dot(r, a)]) for a in w]
    while len(P) < n:
        for _ in range(192):
            x = rng.getrandbits(64)
            new = [t.basis(z + [b.dot(x, a)]) for a, z in zip(w, bases)]
            if all(len(z) == len(P) + 1 for z in new):
                bases = new
                P.append(x)
                break
        else:
            return None
    from ..eleven.transport import unequal

    old = unequal(w, e, r, seed)
    assert P == old["projection"]
    return old, retract(w, e, old)


def overlaps():
    result = {}
    for k in ["2", "9"]:
        r = json.loads((b.TEN / "transport.json").read_text())[k]
        cols, w, e = b.data(r)
        panels = []
        # Each extra measured coordinate cuts one actual presentation down
        # to the retained dimension. Rebuild every overlap after the cut.
        for i in [-1] + [i for i, a in enumerate(w) if len(a) == 18]:
            more = [list(a) for a in cols]
            if i >= 0:
                x = next(
                    1 << j
                    for j in range(64)
                    if b.dot(1 << j, w[i]) and b.dot(1 << j, w[i]) != b.dot(r["reading"], w[i])
                )
                more[i].append(x)
            spaces = [b.t.kernel(a) for a in more]
            edges = {(p, q): b.t.kernel(more[p] + more[q]) for p, q in e}
            attempts = []
            best = None
            for seed in range(2200, 2224):
                hit = moving(spaces, edges, r["reading"], seed)
                if hit is None:
                    continue
                old, z = hit
                assert z["bound"] <= z["loss"] <= z["before"]
                attempts.append([seed, z["before"], z["loss"]])
                if not best or z["loss"] < best["loss"]:
                    best = dict(seed=seed, projection=old["projection"], **z)
            assert best
            panels.append(dict(cut=i, coordinate=x if i >= 0 else None, trials=attempts, best=best))
        result[k] = panels
    return result


def run(times, inputs):
    return dict(overlaps=overlaps(), products=products())
