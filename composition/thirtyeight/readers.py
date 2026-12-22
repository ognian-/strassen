"""Minimize first encounters of three owners on B-paired probes."""

from ..thirtyseven.readers import packs, cover, named
from collections import Counter
from random import Random


def schedule():
    import highspy as hi

    Q = packs()
    priv = cover(Q)["private"]
    A, B, C = [
        {x: i for i, (p, v) in enumerate(g) for x in v[:-1]} for _, g in Q["packs"]
    ]
    keys = {
        (A.get(x, -1), b, C.get(x, -1)): x for x, b in sorted(B.items(), reverse=True)
    }
    choices = [
        (a, b, c, i, j)
        for a, b, c in sorted(keys)
        for i in range(1 + (a >= 0))
        for j in range(1 + (c >= 0))
    ]
    h = hi.Highs()
    h.silent()
    h.setOptionValue("threads", 1)
    h.setOptionValue("mip_rel_gap", 0.0)
    V = [h.addBinary() for _ in choices]

    def group(cond):
        return [v for v, t in zip(V, choices) if cond(*t)]

    for b0 in range(80):
        h.addConstr(sum(group(lambda a, b, c, i, j: b == b0)) == 1)
    for k, n in [(0, 83), (2, 61)]:
        for t in range(n):
            first = [v for v, r in zip(V, choices) if r[k] == t and r[3 + k // 2]]
            later = [v for v, r in zip(V, choices) if r[k] == t and not r[3 + k // 2]]
            if not first:
                assert k == 0
                continue
            h.addConstr(sum(first) <= 1)
            if k == 2:
                h.addConstr(sum(first) == 1)
            for x in later:
                h.addConstr(x <= sum(first))
    objective = sum(group(lambda a, b, c, i, j: i and j))
    logs = []
    for _ in range(201):
        h.minimize(objective)
        assert h.getModelStatus() == hi.HighsModelStatus.kOptimal
        ids = [i for i, v in enumerate(V) if h.val(v) > 0.5]
        logs.append([round(h.getObjectiveValue()), len(ids)])
        done = []
        seen = set()
        while ids:
            ready = [
                k
                for k in ids
                if all(
                    t < 0 or flag or (j, t) in seen
                    for j, (t, flag) in enumerate(
                        zip(choices[k][::2][:2], choices[k][3:])
                    )
                )
            ]
            if not ready:
                break
            k = max(ready, key=lambda u: sum(choices[u][3:]))
            a, b, c, i, j = choices[k]
            ids.remove(k)
            x = keys[a, b, c]
            assert (i, j) == (
                a >= 0 and (0, a) not in seen,
                c >= 0 and (1, c) not in seen,
            )
            seen.update([(0, a), (1, c)])
            owners = ([a] if i else []) + ([b + 83]) + ([163 + c] if j else [])
            done.append([x, owners, [priv[u] for u in owners[:-1]]])
        if ids:
            h.addConstr(sum(V[u] for u in ids) <= len(ids) - 1)
            continue
        if not all(i + len(row[1]) <= 80 for i, row in enumerate(done)):
            h.addConstr(sum(V[u] for u in range(len(V)) if h.val(V[u]) > 0.5) <= 79)
            continue
        assert sum(len(t[1]) == 3 for t in done) == logs[-1][0]
        return dict(log=logs, plan=done)
    raise RuntimeError("cycle limit")


def panel(children, fixed, states, f, cut, ban, must, keys):
    rng = Random(38126)
    totals = Counter()
    witnesses = {}
    for _ in range(120000):
        pool = [(a, states[a]) for a in children]
        tree = []
        while len(pool) > 1:
            a, u = pool.pop(0)
            b, v = pool.pop(rng.randrange(len(pool)))
            if a | b in ban:
                break
            pool.append((a | b, f.join(u, v)[0]))
            tree.append(a | b)
        else:
            assert must <= fixed | set(tree) and len(fixed | set(tree)) == 94
            v = pool[0][1]
            prices = [
                p + f.empty(v & x).bit_count() - f.empty(x).bit_count()
                for p, x in map(keys.get, range(1, 19))
            ]
            answer = tuple(i for i, p in enumerate(prices, 1) if p == min(prices))
            totals[answer] += 1
            witnesses.setdefault(answer, [prices, tree])
    return [[a, n, witnesses[a]] for a, n in sorted(totals.items())]


def run(times, inputs):
    result = schedule()
    return dict(result, trees=named(panel))
