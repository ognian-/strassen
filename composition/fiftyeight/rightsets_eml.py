"""Old codes reused at the fourth report, with all continuations checked."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, pairwise

from ..fiftyseven import rightsets_eml as prior
from ..fiftyseven.rightsets import read


def narrow(g, common):
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    D, H, w, before, steps, A, last, domains = prior.setup(common)
    ceiling = 12322 if common else 6144
    infinity = 1000000
    size = 1 << w
    todo = sorted(last)
    matrix = np.full((len(todo), size), infinity, dtype=np.int32)
    fixed = dict(steps)
    src = {}
    for name, Q in A.items():
        for _, _, k in Q:
            assert src.setdefault(k, name) == name

    @cache
    def allowed(x, d):
        return frozenset(i for i in range(size) if (x ^ i).bit_count() <= 4 - d)

    @cache
    def cost(args):
        base = 0
        weights = Counter()
        current = None
        for v, z, n, t in args:
            candidates = allowed(v, z)
            if t >= 0:
                candidates = candidates & {t}
            current = candidates if current is None else current & candidates
            if not current:
                return
            base += z * n
            weights[v] += n
        costs = [
            sum(n * (i ^ v).bit_count() for v, n in weights.items()) for i in current
        ]
        return base, list(current), costs

    # Visit affected final rows first. Reuse an unaffected row only when
    # neither its parent name nor the name written by its earlier address
    # can change. Overwriting one destination can affect many histories.
    affected = defaultdict(set)
    for i, t in enumerate(todo):
        for word, ch, x, b in last[t]:
            affected[word].add(i)
            link = src.get((D[word], ch))
            if link is not None:
                affected[link].add(i)
    reference = matrix.copy()
    initial = {}

    def evaluate(P, sample):
        p = D | P
        old = fixed | {k: p[v] for k, v in src.items()}
        base = before + sum(initial.values())
        changed = dict(P)
        todo_rows = (
            sorted(set().union(*(affected[k] for k in P))) if P else range(len(todo))
        )
        updates = []
        for i in todo_rows:
            t = todo[i]
            args = []
            for (word, ch, x, b), n in last[t].items():
                v = p[word]
                args.append((v, b + (v ^ x).bit_count(), n, old.get((v, ch), -1)))
            pay = cost(tuple(args))
            if pay is None:
                return "empty"
            fee, cols, Z = pay
            base += fee - initial.get(i, 0)
            if not P:
                initial[i] = fee
            updates.append((i, cols, Z))
        matrix = reference.copy()
        for i, cols, Z in updates:
            matrix[i].fill(infinity)
            matrix[i, cols] = Z
        if not P:
            reference[:] = matrix

        base += sum(
            n * sum((p[i] ^ p[j]).bit_count() for i, j in pairwise(path))
            for path, n in H[3].items()
        )
        x, y = linear_sum_assignment(matrix)
        price = base + int(matrix[x, y].sum())
        if price >= infinity:
            return "hall"
        if price >= ceiling:
            return "tie" if price == ceiling else "dearer"

        def point(name):
            return g.base ^ sum(1 << g.letter[a] for a in name)

        pre = defaultdict(list)
        for name, val in p.items():
            if len(name) < 5:
                pre[val].append(point(name))
        check = prior.reduce_matrix(
            g, pre, [[point(z)] for z in todo], matrix.copy(), range(size)
        )
        sample.append([changed, price, base, check[:4] if check else None])
        if check and base + check[2] < ceiling:
            return "unresolved"
        return "ruled"

    used = {D[t]: t for t in domains}
    assert evaluate({}, []) == "tie"
    # Two distinct codes must be vacated. Choose a pair, and allow every
    # pair of destinations other than just exchanging their codes.
    examples = []
    stat = Counter()
    for x, y in combinations(sorted(domains), 2):
        permit = {D[x], D[y]}
        for v in domains[x] - {D[x]}:
            if v in used and v not in permit:
                continue
            for z in domains[y] - {D[y], v}:
                if z in used and z not in permit:
                    continue
                if v == D[y] and z == D[x]:
                    continue
                stat[evaluate({x: v, y: z}, examples)] += 1
    return {"counts": dict(stat), "promises": examples}


def alias(g):
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    from ..fiftyfive import fourthlight as lv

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

    # A branch fixes aliases as equations on *all* late edges. Never assume
    # pairwise consistency is sufficient. Queue bounds are exact matchings.
    from heapq import heappop, heappush

    pending = []

    @cache
    def push(ban, force):
        counts["calls"] += 1
        M = A.copy()
        for i, j in ban:
            M[i, j] = 1000000
        for i, j in force:
            M[i, :j] = 1000000
            M[i, j + 1 :] = 1000000
        I, J = linear_sum_assignment(M)
        price = 11949 + int(M[I, J].sum())
        if price < 14051:
            heappush(pending, (price, ban, force, tuple(map(int, J))))

    push((), ())
    while pending:
        fee, ban, force, J = heappop(pending)
        plan = tuple((i, j) for i, j in enumerate(J) if S[j] in invisible)
        needs = implications(plan)
        if needs is not None and all(J[i] == j for i, j in needs):
            vals = [S[j] for j in J]
            break
        counts["joint"] += 1
        # A deficient subfamily also forbids this assignment. Either omit
        # its first free member, or force it and branch on the next.
        core = list(plan)
        for t in plan:
            alt = [x for x in core if x != t]
            L = implications(alt)
            if L is None or any(J[i] != j for i, j in L):
                core, needs = alt, L
        Y = set(force)
        for t in core:
            if t not in Y:
                push(tuple(sorted((*ban, t))), tuple(sorted(Y)))
                Y.add(t)
        if needs is not None:
            push(ban, tuple(sorted(Y | set(needs))))
    else:
        fee, vals = 14051, []

    answer = {
        "bound": fee,
        "rules": len(rule),
        "implications": sum(len(v) > 1 for v in rule.values()),
        "solve": dict(counts),
    }
    if not vals:
        return answer
    codes = old | dict(zip(E.new, vals, strict=True))
    answer["assign"] = codes
    answer["names"] = [
        [w, invisible[s]] for w, s in zip(E.new, vals, strict=True) if s in invisible
    ]
    answer["completion"] = complete(g, words, codes, edges, observed)

    # Optional coalescence with the old fallback sink. Even if it is
    # allowed to share a code, every named incoming edge must agree.
    def key(x):
        w = words[x]
        if w in D:
            return w
        short = w.replace("k", "")
        return short if short in D else "*"

    delta = {w: {} for w in [*D, "*"]}
    for x, k, y in g.edges:
        assert delta[key(x)].setdefault(k, key(y)) == key(y)
    permitted = []
    M = A.copy()
    for i, j in rule:
        pair = [E.new[i], invisible[S[j]]]
        f, _ = prior.close(delta, [pair])
        anchored = {f(w): v for w, v in old.items()}
        final = {f(w) for w in visible}
        if len(anchored) != len(old) or len(final) != len(visible):
            M[i, j] = 1000000
            continue
        if any(
            f(w) in anchored
            and (anchored[f(w)] not in S or A[u, S.index(anchored[f(w)])] >= 1000000)
            for u, w in enumerate(E.new)
        ):
            M[i, j] = 1000000
            continue
        permitted.append([*pair, [t for t in D if f(t) == f("*")]])
    I, J = linear_sum_assignment(M)
    answer["single_sink"] = [11949 + int(M[I, J].sum()), permitted]
    # Keep both legal LVII aliases locked. Buy one additional old name
    # only if the physical equality closure permits a strict saving.
    historic = read("rightsets", 57)["eml"]["unseeded"]["pairs"]
    kept = [(E.new.index(x), S.index(v)) for x, w, v in historic]
    candidates = []
    c_accepted = 0
    M = A.copy()
    for j, w in enumerate(S):
        if w in invisible:
            M[:, j] = 1000000
    for i, j in kept:
        M[i, :] = 1000000
        M[i, j] = A[i, j]
    for i, j in rule:
        if any(i == x or j == y for x, y in kept):
            continue
        L = implications([*kept, (i, j)])
        if L is None or len(L) != 3:
            continue
        c_accepted += 1
        Z = M.copy()
        Z[i, :] = 1000000
        Z[i, j] = A[i, j]
        r, t = linear_sum_assignment(Z)
        price = 11949 + int(Z[r, t].sum())
        if price < 14051:
            candidates.append((price, i, j, [S[h] for h in t]))
    proposals = []
    for price, i, j, selection in sorted(candidates)[:3]:
        H = old | dict(zip(E.new, selection, strict=True))
        score = complete(g, words, H, edges, observed)
        proposals.append(
            [price, E.new[i], invisible[S[j]], score, H if score[0] == "ok" else {}]
        )
    answer["third_alias"] = [c_accepted, len(candidates), proposals]

    return answer


def complete(g, words, codes, edges, observed):
    # Populate every assigned equivalence class. Only predecessors of a
    # prescribed value need explicit placement. Others can use one sink.
    by_code = defaultdict(list)
    for w, nodes in observed.items():
        by_code[codes[w]].extend(nodes)
    colors = {v: p[0] for v, p in by_code.items()}
    f, own = prior.close(edges, list(by_code.values()))
    graph = {
        x: {k: f(y) for k, y in own.get(x, edges[x]).items()}
        for x in edges
        if f(x) == x
    }
    old = {v: f(x) for v, x in colors.items()}
    size = len(set(old.values()))
    assert size == len(old)
    preferences = defaultdict(Counter)
    for x, w in words.items():
        dest = codes.get(w, codes.get(w.replace("k", "")))
        if dest is not None:
            preferences[f(x)][dest] += 1
    # Keep only immediate predecessors with an obligation and process
    # each merger on the smaller quotient, without replaying previous ones.
    # Each successful merge changes only incident entries. Keep the
    # reverse relation so every priced successor exposes all obligations.
    back = {x: set() for x in graph}
    for x, row in graph.items():
        for k, z in row.items():
            back[z].add((x, k))

    def attempt(x, y, certificate):
        todo = [(x, y)]
        local = {}
        parent = {}
        pinned = certificate.copy()

        def find(a):
            while a in parent:
                a = parent[a]
            return a

        while todo:
            u, v = todo.pop()
            i, j = find(u), find(v)
            if i == j:
                continue
            if j in pinned:
                if i in pinned:
                    return
                pinned[i] = pinned.pop(j)
            parent[j] = i
            if i not in local:
                local[i] = dict(graph[i])
            for k, t in local.pop(j, graph[j]).items():
                if k in local[i]:
                    todo.append((local[i][k], t))
                else:
                    local[i][k] = t
        changed = parent.keys() | local.keys()
        for z in changed:
            for k, w in graph[z].items():
                back[w].remove((z, k))
        for z in parent:
            r = find(z)
            for u, k in back.pop(z):
                graph[u][k] = r
                back[r].add((u, k))
            del graph[z]
        for z, row in local.items():
            graph[z] = {k: find(t) for k, t in row.items()}
            for k, t in graph[z].items():
                back[t].add((z, k))
        return {i: find(i) for i in parent}

    parents = {}
    spare = sorted(set(range(128)) - set(colors))
    trials = []
    links = 0
    while True:
        certificate = {x: v for v, x in old.items()}
        assert len(certificate) == len(old)
        U = {x for t in certificate for x, _ in back[t] if x not in certificate}
        if not U:
            break
        x = min(U, key=lambda x: (-max(preferences[x].values(), default=0), x))
        if links < 12:
            trials.append([len(U), x])
        for v in [j for j, _ in preferences[x].most_common()] + sorted(old):
            loc = attempt(x, old[v], certificate)
            if not loc:
                continue
            links += 1
            old = {v: loc.get(z, z) for v, z in old.items()}
            parents.update(loc)
            break
        else:
            if len(spare) < 2:
                return ["failed", len(U), links, trials]
            old[spare.pop()] = x

    def output(x):
        z = f(x)
        while z in parents:
            z = parents[z]
        return certificate.get(z, spare[0])

    table = {}
    real = {x: output(x) for x in g.nodes}

    for x, k, y in g.edges:
        assert table.setdefault((real[x], k), real[y]) == real[y]
    Q = g.buy([0, 0], 7, lambda c, j: table[c, j], 4)
    return [
        "ok",
        Q["price"],
        sum(r[5][0] for r in Q["dates"]),
        Q["graph"],
        len(table),
        links,
        len(spare),
        trials,
    ]


def run(times, inputs):
    from time import perf_counter

    from ..fiftyfive import fourthlight as lv

    out = {}
    start = perf_counter()
    g = lv.extend()
    times["frame"] = perf_counter() - start
    for name, execute in (
        ("persistent", lambda: narrow(g, False)),
        ("shared", lambda: narrow(g, True)),
        ("aliases", lambda: alias(g)),
    ):
        start = perf_counter()
        out[name] = execute()
        times[name] = perf_counter() - start
    return out
