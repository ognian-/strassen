"""One erasure and substitution in the fixed first-encounter schedule."""

from itertools import combinations

from ..thirtyseven.readers import packs
from .common import get, past


def cover(groups, need=2, limit=None):
    import highspy as hi

    pairs = [s ^ t for g in groups for s, t in combinations(g, 2)]
    keys = sorted(set.union(*pairs))
    h = hi.Highs()
    h.silent()
    h.setOptionValue("threads", 1)
    h.setOptionValue("mip_rel_gap", 0.0)
    V = {x: h.addBinary() for x in keys}
    if limit is not None:
        h.addConstr(sum(V[x] for x in keys if x < 0) <= limit)
    for t in pairs:
        h.addConstr(sum(V[x] for x in t) >= need)
    h.minimize(sum(V.values()))
    if limit is not None and h.getModelStatus() == hi.HighsModelStatus.kInfeasible:
        return None
    assert h.getModelStatus() == hi.HighsModelStatus.kOptimal
    take = sorted(x for x in keys if h.val(V[x]) > 0.5)
    assert round(h.getInfo().mip_dual_bound) == len(take)
    for x in take:
        assert all(len((set(take) - {x}) & q) >= need - 1 for q in pairs)
    return [len(keys), min(map(len, pairs)), take]


def run(times, inputs):
    z = past(43, "pins")
    panels = [[set(t[1]) for t in p["trees"]] for p in z.values()]
    others = [[set(t[1]) for t in s] for s in get("pins")["trees"]]
    limits = [cover(g) for g in (panels, others, panels + others)]
    plan = past(41, "readers")["plan"]
    families = [set(g[:-1]) for _, v in packs()["packs"] for _, g in v]
    L = [len(t) for t in families]
    assert set(L) == {16}

    def replay(F):
        private = {
            x: i for i, g in enumerate(F) for x in g if sum(x in s for s in F) == 1
        }
        seen = set()
        log = []
        for j, (x, _, _) in enumerate(plan):
            new = [i for i, g in enumerate(F) if x in g and i not in seen]
            if j + len(new) > 83:
                return
            qs = []
            for i in new[:-1]:
                v = next((k for k in sorted(F[i]) if private.get(k) == i), None)
                if v is None:
                    return
                qs.append(v)
            seen.update(new)
            log.append([x, new, qs])
        return log, sorted(set(range(len(F))) - seen)

    base, miss = replay(families)
    assert max(miss) < 83 and all(a[1] == b[1] for a, b in zip(base, plan))
    tests = []
    for j, s in enumerate(sum(others, [])):
        # Test the full tree first. Restrict its probe menu to the
        # original number of questions and exclude other pack members.
        trials = []
        for lo, hi in [(0, 83), (83, 163), (163, 224)]:
            region = set.union(*families[lo:hi])
            conflict = sum(bool(s & f) for f in families[lo:hi])
            assert conflict > 1
            for k in range(lo, hi):
                allowed = s - (region - families[k])
                first = [x for x, _, _ in plan if x in allowed]
                if not first:
                    continue
                g = set((first + sorted(allowed - set(first)))[:16])
                if len(g) != 16:
                    continue
                trial = families[:]
                trial[k] = g
                q = replay(trial)
                if q and set(q[1]) <= set(miss):
                    events = sum(a[1] != b[1] for a, b in zip(base, q[0]))
                    trials.append(
                        [
                            sum(len(t[2]) for t in q[0]),
                            sum(len(t[1]) == 3 for t in q[0]),
                            -events,
                            k,
                            sorted(g),
                            q[0],
                        ]
                    )
        tests.append([j, len(trials), min(trials, default=None)])
    return dict(
        limits=limits,
        base=[len(miss), sum(len(t[2]) for t in base)],
        substitutions=tests,
    )
