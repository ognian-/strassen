"""Exact obstruction families for a summary of the directed count table."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

from ..fiftyfour._walkmenus import blockers, cuts, ids, mask, minimal
from ..liv_pilot.punctures import cells, conjugacy, reduce_word


@cache
def dual(n):
    graph = defaultdict(list)
    for i, (p, *_) in enumerate(cells(n)):
        a, b = p
        v = [
            (x, y)
            for x in range(a // 3, a // 3 + 2)
            for y in range(b // 3, b // 3 + 2)
            if max(abs(3 * x - a), abs(3 * y - b), abs(3 * x - a - 3 * y + b)) <= 2
        ]
        assert len(v) == 3
        for x, y in combinations(sorted(v), 2):
            if x[0] < y[0] and x[1] < y[1]:
                x, y = y, x
            graph[x, y].append(i + 1)
    return graph


def faces(n, E):
    adj = defaultdict(list)
    D = set(E)
    for e, B in dual(n).items():
        if e in D:
            continue
        x, y = B if len(B) == 2 else [*B, 0]
        adj[x].append(y)
        adj[y].append(x)
    seen = set()
    out = []
    for i in range(6 * n * n + 1):
        if i in seen:
            continue
        queue = [i]
        seen.add(i)
        for x in queue:
            for y in adj[x]:
                if y not in seen:
                    queue.append(y)
                    seen.add(y)
        if i:
            out.append(mask(queue))
    assert len(out) == len(D) - len({a for a, _ in D}) + 1
    return out


def failures(n, R, readings, L, free):
    """Minimal deletions that keep at least two different targets confused."""
    target = "free" if free else "word"
    if len({R[i][target] for i in L}) == 1:
        return (), ()
    F = faces(n, R[L[0]]["edge"])
    S = [next(ids(f)) for f in F]
    bad = []
    for t in range(1 << len(F)):
        keep = {s for b, s in enumerate(S) if t >> b & 1}
        d = {}
        for i in L:
            q = tuple(u for u in readings[i] if abs(u) in keep)
            q = conjugacy(q) if free else reduce_word(q)
            v = R[i][target]
            if d.setdefault(q, v) != v:
                bad.append(sum(g for b, g in enumerate(F) if not t >> b & 1))
                break
    degree = set()
    for i, j in combinations(L, 2):
        if R[i][target] == R[j][target]:
            continue
        U = tuple(sorted({mask(u) for u in cuts(R, i, j, "Q" if free else "K")}))
        degree.update(blockers(U))
    return tuple(minimal(bad)), tuple(minimal(degree))


def demands(R, readings, public, free):
    per = defaultdict(list)
    for i, t in enumerate(R):
        per[t["edge"], t["word"][0] if public else 0].append(i)
    out = []
    for (e, x), L in per.items():
        bad, degree = failures(3, R, readings, L, free)
        assert all(any(v & u == u for u in degree) for v in bad)
        out.append((e, x, L, bad, degree))
    return out


def sat(items, cap, t, inner, lower=False):
    """Singleton-only demands suffice for lower bounds, arbitrary sites allowed."""
    constraints = sorted(
        {
            tuple(sorted(x & inner for x in q if not lower or x.bit_count() == 1))
            for q in items
            if q
        },
        key=lambda q: (-len(q), q),
    )
    if any(0 in q for q in constraints):
        return
    active = sorted({x for q in constraints for b in q for x in ids(b)})
    if t * cap < sum(
        1 for x in active if any((1 << (x - 1)) in q for q in constraints)
    ):
        return
    with Solver(name="cadical195") as s:
        top = t * 54
        for j in range(t):
            if len(active) > cap:
                e = CardEnc.atmost(
                    [j * 54 + x for x in active],
                    cap,
                    top_id=top,
                    encoding=EncType.seqcounter,
                )
                s.append_formula(e.clauses)
                top = max(top, e.nv)
        for i, q in enumerate(constraints):
            s.add_clause([top + j + 1 for j in range(min(t, i + 1))])
            for v in q:
                for j in range(min(t, i + 1)):
                    s.add_clause([-(top + j + 1)] + [j * 54 + x for x in ids(v)])
            top += t
        if not s.solve():
            return
        take = set(s.get_model())
        ans = [[x for x in active if j * 54 + x in take] for j in range(t)]
        assert all(len(U) <= cap for U in ans)
        assert all(any(all(v & mask(U) for v in q) for U in ans) for q in items)
        return ans


def compare(C, inner, cap=12):
    # Lower with the full ordered reading on all cells.
    Q = [q for *_, q, h in C]
    P = [h for *_, q, h in C]
    same = sum(set(q) != set(p) for q, p in zip(Q, P, strict=True))
    for t in range(1, 6):
        # Clauses at one site must be covered by distinct spatial cells.
        U = sat(
            [tuple(x for x in q if x.bit_count() == 1) for q in Q],
            cap,
            t,
            (1 << 54) - 1,
        )
        if U:
            break
    else:
        raise AssertionError
    # A stronger decoder, requiring the bounded-degree reading, attains the bound.
    U = sat(P, cap, t, mask(inner))
    assert U
    return {"messages": t, "word_vs_degree_different": same, "menus": U}


def swaps(a, b):
    # Components on the six triangles incident with any vertex.
    Q = list(permutations(range(3), 2))
    E = defaultdict(list)
    for (i, j), (k, l) in permutations(Q, 2):
        if Counter([(a, i), (j, k), (l, b)]) != Counter([(a, k), (l, i), (j, b)]):
            E[i, j].append((k, l))
    sizes = []
    done = set()
    for p in Q:
        if p in done:
            continue
        block = [p]
        done.add(p)
        for u in block:
            for v in E[u]:
                if v not in done:
                    done.add(v)
                    block.append(v)
        sizes.append(len(block))
    return sorted(sizes)
