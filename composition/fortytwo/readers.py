"""Minimize first encounters of three owners on B-paired probes."""

from ..thirtyseven.readers import packs, cover


def schedule(relax=False):
    import highspy as hi

    Q = packs()
    priv = cover(Q)["private"]
    A, B, C = [
        {x: i for i, (p, v) in enumerate(g) for x in v[:-1]} for _, g in Q["packs"]
    ]
    keys = {
        (A.get(x, -1), b, C.get(x, -1)): x for x, b in sorted(B.items(), reverse=True)
    }
    keys.update(
        {
            (A.get(x, -1), dummy, C.get(x, -1)): x
            for dummy in (80, 81, 82, 83)
            for x in sorted((set(C) | set(A)) - (set() if relax else set(B)))
        }
    )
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

    for b0 in range(84):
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
    objective = sum(group(lambda a, b, c, i, j: i and j and b < 80))
    logs = []
    for _ in range(201):
        h.minimize(objective)
        assert h.getModelStatus() == hi.HighsModelStatus.kOptimal
        if relax:
            info = h.getInfo()
            assert abs(info.mip_dual_bound - h.getObjectiveValue()) < 1e-7
            return dict(
                bound=round(info.mip_dual_bound),
                choices=len(choices),
                nodes=info.mip_node_count,
            )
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
            k = max(ready, key=lambda u: sum(choices[u][3:]) + (choices[u][1] < 80))
            a, b, c, i, j = choices[k]
            ids.remove(k)
            x = keys[a, b, c]
            assert (i, j) == (
                a >= 0 and (0, a) not in seen,
                c >= 0 and (1, c) not in seen,
            )
            seen.update([(0, a), (1, c)])
            owners = (
                ([a] if i else [])
                + ([b + 83] if b < 80 else [])
                + ([163 + c] if j else [])
            )
            done.append([x, owners, [priv[u] for u in owners[:-1]]])
        if ids:
            h.addConstr(sum(V[u] for u in ids) <= len(ids) - 1)
            continue
        if not all(i + len(row[1]) <= 84 for i, row in enumerate(done)):
            h.addConstr(sum(V[u] for u in range(len(V)) if h.val(V[u]) > 0.5) <= 83)
            continue
        assert sum(len(t[1]) == 3 for t in done) == logs[-1][0]
        return dict(log=logs, plan=done)
    raise RuntimeError("cycle limit")


def run(times, inputs):
    result = schedule()
    return result
