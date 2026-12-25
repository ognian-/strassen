"""One evaluation per vertex. A result is paid before any operand dies."""

from collections import deque
from itertools import combinations


def boundaries(parents, end, order):
    """Include the just-produced value. A repeated port still points to one value."""
    assert sorted(order) == list(range(len(parents)))
    left = [0] * len(parents)
    for p in parents:
        for i in p:
            left[i] += 1
    live = set()
    for i in order:
        assert parents[i] <= live
        live.add(i)
        yield frozenset(live)
        for j in parents[i] | {i}:
            if j != i:
                left[j] -= 1
            if left[j] == 0 and j not in end:
                live.remove(j)
    assert live == set(end)


def closure(parents):
    below = []
    for i, p in enumerate(parents):
        assert all(0 <= j < i for j in p)
        below.append(p.union(*(below[j] for j in p)))
    return below


def cut(parents, end, w, i, before=(), after=()):
    """Least cost on a legal cut just before i, plus the charge of i.

    A source vertex j means that the value is computed. A source vertex j+n
    means that every user has it already and that it is no longer required.
    Return the smallest minimizing ideal and the pinned vertices used in a flow.
    """
    n = len(w)
    s, t = 2 * n, 2 * n + 1
    big = 1 + sum(w)
    adj = [[] for _ in range(t + 1)]
    dest = []
    cap = []

    def add(a, b, c=big):
        adj[a].append(len(cap))
        adj[b].append(len(cap) + 1)
        dest.extend([b, a])
        cap.extend([c, 0])
        return len(cap) - 2

    for j, p in enumerate(parents):
        add(j, n + j, w[j])
        for x in sorted(p):
            add(j, x)
            add(n + x, j)
        if j in end:
            add(n + j, t)
    for x in sorted(parents[i]):
        add(s, x)
    add(i, t)
    start = {x: add(s, x) for x in before}
    finish = {x: add(x, t) for x in after}

    def push(x, amount):
        if x == t:
            return amount
        total = 0
        while step[x] < len(adj[x]):
            k = adj[x][step[x]]
            y = dest[k]
            if cap[k] and depth[x] + 1 == depth[y]:
                a = push(y, min(cap[k], amount - total))
                total += a
                cap[k] -= a
                cap[k ^ 1] += a
                if total == amount:
                    return total
            step[x] += 1
        return total

    answer = w[i]
    while answer < big:
        depth = [-1] * (t + 1)
        depth[s] = 0
        q = deque([s])
        while q and depth[t] < 0:
            x = q.popleft()
            for k in adj[x]:
                y = dest[k]
                if cap[k] and depth[y] < 0:
                    depth[y] = depth[x] + 1
                    q.append(y)
        if depth[t] < 0:
            active = {j for j in range(n) if depth[j] >= 0}
            assert (
                i not in active
                and set(before) <= active
                and not active.intersection(after)
            )
            assert all(parents[j] <= active for j in active | {i})
            live = active & (
                set(end).union(*(p for j, p in enumerate(parents) if j not in active))
            )
            # The displayed cut and integer flow coincide.
            assert answer == sum(w[j] for j in live | {i})
            return (
                answer,
                active,
                [j for j, e in start.items() if cap[e ^ 1]],
                [j for j, e in finish.items() if cap[e ^ 1]],
            )
        step = [0] * (t + 1)
        answer += push(s, big)
    return big, None, [], []


def var(i, j, n):
    assert i != j
    return 1 + i * n + j if i < j else -(1 + j * n + i)


def install(solver, below, chosen, i):
    """All comparisons in the chosen set form a linear extension."""
    n = len(below)
    for j in chosen:
        e = var(j, i, n)
        solver.add_clause([e, -e])
        if j in below[i]:
            solver.add_clause([e])
        if i in below[j]:
            solver.add_clause([-e])
    for j, k in combinations(chosen, 2):
        c = [var(j, k, n), var(k, i, n), var(i, j, n)]
        solver.add_clause(c)
        solver.add_clause([-e for e in c])
    chosen.append(i)


def forbid(i, left, right, n):
    return [var(i, j, n) for j in left] + [var(j, i, n) for j in right]


def impossible(parents, fail):
    """Check that the forbidden positions cover all linear orders on the pins."""
    from pysat.solvers import Glucose4

    below = closure(parents)
    with Glucose4() as sat:
        chosen = []
        for i in sorted({x for _, root, b, c in fail for x in [root, *b, *c]}):
            install(sat, below, chosen, i)
        for _, i, b, c in fail:
            sat.add_clause(forbid(i, b, c, len(parents)))
        return not sat.solve()


def trial(parents, end, w, limit):
    """Exact separation algorithm. Optional regeneration of orders and conflicts.

    A failed trial returns the forbidden placements. A successful one gives the
    entire order. Each pass forbids at least one ordering or pins another gate.
    """
    from pysat.solvers import Cadical195

    n = len(parents)
    below = closure(parents)
    with Cadical195() as sat:
        chosen = []
        conflicts = []
        while sat.solve():
            model = sat.get_model()

            def rank(i, model=model):
                return sum(
                    model[abs(e) - 1] == e
                    for j in chosen
                    if j != i
                    for e in [var(j, i, n)]
                )

            word = sorted(chosen, key=rank)
            done = set()
            order = []
            ok = True
            for k, i in enumerate(word):
                value, A, B, C = cut(parents, end, w, i, word[:k], word[k + 1 :])
                assert A is not None
                if value > limit:
                    # Removing a pin carrying no flow keeps the same lower bound.
                    assert cut(parents, end, w, i, B, C)[0] > limit
                    for j in B + C:
                        b = [v for v in B if v != j]
                        c = [v for v in C if v != j]
                        if cut(parents, end, w, i, b, c)[0] > limit:
                            B, C = b, c
                    sat.add_clause(forbid(i, B, C, n))
                    conflicts.append([0, i, B, C])
                    ok = False
                elif ok:
                    assert done <= A
                    order += sorted(A - done) + [i]
                    done = A | {i}
            if not ok:
                continue
            order += sorted(set(range(n)) - done)
            value, k = max(
                (sum(w[i] for i in p), j)
                for j, p in enumerate(boundaries(parents, end, order))
            )
            if value <= limit:
                return order, []
            i = order[k]
            assert i not in chosen
            install(sat, below, chosen, i)
        return None, conflicts
