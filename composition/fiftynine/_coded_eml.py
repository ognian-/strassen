"""Third equations and necessary off-calendar colors in the full EML graph."""

from collections import Counter, defaultdict
from itertools import combinations

from ..fiftyeight.rightsets_eml import complete
from ..fiftyseven import rightsets_eml as prior
from ..fiftyseven.rightsets import read


def alias(*, candidate=None):
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    from ..fiftyfive import fourthlight as lv

    g = lv.extend() if candidate is None else candidate
    E = lv.Extension(g)
    D = read("cycleprice")["proof"]["codes"]
    words = {x: lv.name(g, x) for x in g.nodes}
    visible = {words[x] for x in g.dates[-1]}
    invisible = {D[x]: x for x in E.old if x not in visible}
    S = sorted(set(range(128)) - {D[x] for x in visible & set(E.old)})
    H, Q, N = E.rows[-1]
    sel = H[:, -1] >= 63
    H, Q, N = H[sel], Q[sel], N[sel]
    T = np.array([D[x] for x in E.old])
    orig = T[H[:, :-1]]
    fees = E.dist[orig[:, 1:], orig[:, :-1]].sum(1)
    dist = E.dist[orig[:, -1, None], np.asarray(S)]
    A = np.zeros((63, len(S)), dtype=np.int64)
    F = dist * N[:, None]
    F[dist + fees[:, None] + Q[:, None] > 12] = 1000000
    np.add.at(A, H[:, -1] - 63, F)

    observed = defaultdict(list)
    for x in {x for B in g.dates for x in B}:
        observed[words[x]].append(x)
    edges = {x: g.next[x] for x in g.nodes}
    root, own = prior.close(edges, list(observed.values()))
    graph = {
        x: {k: root(y) for k, y in own.get(x, edges[x]).items()}
        for x in edges
        if x == root(x)
    }
    node = {w: root(observed[w][0]) for w in observed}
    old = {w: D[w] for w in E.old}

    def implications(group):
        f, _ = prior.close(
            graph, [(node[E.new[i]], node[invisible[S[j]]]) for i, j in group]
        )
        assigned = {f(node[w]): code for w, code in old.items()}
        new = [f(node[x]) for x in E.new]
        if len(assigned) < 63 or len(set(new)) < 63:
            return
        need = []
        for i, x in enumerate(new):
            if x in assigned:
                code = assigned[x]
                if code not in S or A[i, S.index(code)] >= 1000000:
                    return
                need.append((i, S.index(code)))
        return need

    rule = {}
    for i in range(63):
        for j, s in enumerate(S):
            if s not in invisible or A[i, j] >= 1000000:
                continue
            F = implications([(i, j)])
            if F is None:
                A[i, j] = 1000000
            else:
                rule[i, j] = F
    counts = Counter()
    historical = read("rightsets", 57)["eml"]["unseeded"]["pairs"]
    kept = [(E.new.index(x), S.index(v)) for x, w, v in historical]
    # Let the old reserved slots be usable again only after forcing
    # their entire closure. The assignment below ignores any other alias.
    ref = A.copy()
    for j, w in enumerate(S):
        if w in invisible:
            ref[:, j] = 1000000

    def assign(plan, allow=False):
        M = (A if allow else ref).copy()
        for i, j in plan:
            M[i, :] = 1000000
            M[i, j] = A[i, j]
        r, t = linear_sum_assignment(M)
        price = 11949 + int(M[r, t].sum())
        return price, [S[j] for j in t]

    def names(plan):
        return [(E.new[u], invisible[S[v]]) for u, v in plan]

    if candidate is not None:
        return families(A, S, rule, implications, invisible, names)

    anchored = []
    full = []
    for i, j in rule:
        if any(i == x or j == y for x, y in kept):
            continue
        need = implications([*kept, (i, j)])
        if need is None:
            counts["inconsistent"] += 1
            continue
        counts["need" + str(len(need))] += 1
        strict, slots = assign(need)
        free, _ = assign(need, True)
        path, _ = assign([*kept, (i, j)])
        if path < 14051:
            anchored.append([path, strict, free, names([(i, j)])[0], names(need)])
        full.append([strict, free, names([(i, j)])[0]])
    assert len(rule) == 285

    # A priced node may have predecessors that cannot reuse *any*
    # named color even when every other remaining color is unpinned.
    def blockage(codes):
        by_color = defaultdict(list)
        for k, r in node.items():
            by_color[codes[k]].append(r)
        f, extra = prior.close(graph, list(by_color.values()))
        names = {f(r[0]): key for key, r in by_color.items()}
        assert len(names) == len(by_color)
        small = {
            x: {k: f(y) for k, y in extra.get(x, graph[x]).items()}
            for x in graph
            if f(x) == x
        }
        pending = {
            x
            for x, succ in small.items()
            if x not in names and any(y in names for y in succ.values())
        }

        def clash(x, y):
            g, _ = prior.close(small, [(x, y)])
            return len({g(t) for t in names}) < len(names)

        hard = []
        for x in sorted(pending):
            if all(clash(x, t) for t in names):
                hard.append(x)
        pairs = [[x, y] for x in hard for y in hard if x < y and clash(x, y)]
        return [len(small), len(names), len(pending), hard, pairs]

    old_solution = read("rightsets_eml", 58)["aliases"]["assign"]
    controls = [["relaxed", 14027, blockage(old_solution)]]
    cheaper = []
    for need in rule.values():
        price, slots = assign(need)
        if price < 14051:
            cheaper.append((price, slots, names(need)))
    sets = [pair for pair in rule if old_solution[E.new[pair[0]]] == S[pair[1]]]
    alternatives = []
    for k in (2, 3):
        for sub in combinations(sets, k):
            need = implications(sub)
            if need is None:
                continue
            price, slots = assign(need)
            if price < 14051:
                alternatives.append((price, slots, names(need)))
    for price, slots, links in sorted(cheaper)[:1] + sorted(alternatives)[:2]:
        C = old | dict(zip(E.new, slots, strict=True))
        trial = complete(g, words, C, edges, observed)
        controls.append(
            [links, price, blockage(C), trial, C if trial[0] == "ok" else {}]
        )
    return {
        "remaining": dict(counts),
        "anchored": anchored,
        "conditioned": min(x[1] for x in full),
        "restricted": min(x[0] for x in full),
        "cheaper": len(cheaper),
        "subset": len(alternatives),
        "offcalendar": controls,
    }


def families(A, S, eligible, implies, old_slots, names):
    """Minimum necessary matching price per alias set strictly below 14,035."""
    from functools import cache
    from heapq import heappop, heappush

    from scipy.optimize import linear_sum_assignment

    pending = []
    accepted = {}

    @cache
    def push(banned, fixed):
        M = A.copy()
        for i, j in banned:
            M[i, j] = 1000000
        for i, j in fixed:
            M[i, :j] = 1000000
            M[i, j + 1 :] = 1000000
        I, J = linear_sum_assignment(M)
        price = 11949 + int(M[I, J].sum())
        if price < 14035:
            heappush(pending, (price, banned, fixed, tuple(map(int, J))))

    push((), ())
    while pending:
        price, ban, force, J = heappop(pending)
        plan = tuple((i, j) for i, j in enumerate(J) if S[j] in old_slots)
        need = implies(plan)

        def fails(pairs, J=J):
            return pairs is None or any(J[i] != j for i, j in pairs)

        legal = not fails(need)
        core = list(plan)
        if legal:
            accepted.setdefault(tuple(names(plan)), price)
        else:
            # Drop superfluous hypotheses before branching on a failed plan.
            for t in plan:
                sub = [x for x in core if x != t]
                close = implies(sub)
                if fails(close):
                    core, need = sub, close
        full = set(force)
        for t in core:
            if t not in full:
                push(tuple(sorted((*ban, t))), tuple(sorted(full)))
                full.add(t)
        if legal:
            # This exact plan is accounted for. Still explore each possible
            # additional identification, allowing multiple orders via cache.
            for t in eligible:
                if t not in ban and all(i != t[0] and j != t[1] for i, j in full):
                    push(ban, tuple(sorted(full | {t})))
        elif need is not None:
            push(ban, tuple(sorted(full | set(need))))
    return accepted
