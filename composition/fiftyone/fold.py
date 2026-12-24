"""Change two shared initializer entries for both constrained transition orders."""

from ..fortyeight.fold import BITS, ORDERS, intersections, past, replay, simulate


def repair(a, b, choice, H, S, bad):
    assert S[0] == S[1]
    cells = past(24, "dispatch")["cells"]
    # A bad pair can only disappear by redirecting an initializer on
    # one of two paths reaching it. Retain the origin with each state.
    paths = {}
    i, V = bad[0]
    from itertools import combinations

    pair = next((p for p in combinations(V, 2) if not all(intersections(p, cells))), V)
    for order, init in zip(ORDERS, S):
        cur = {(t, x): x for x, t in enumerate(init)}

        def record(cur):
            for (j, x), origin in cur.items():
                if j == i and x in pair:
                    paths.setdefault(x, origin)

        for v in order:
            record(cur)
            cur = {(H[j][BITS.index(v)], x | v): o for (j, x), o in cur.items()}
        Q = list(cur)
        for j, x in Q:
            for k, v in enumerate(BITS):
                y = H[j][k], x | v
                if y not in cur:
                    cur[y] = cur[j, x]
                    Q.append(y)
        record(cur)
    assert len(paths) == len(pair)
    from collections import defaultdict

    reach = defaultdict(set)

    def walk(x, t):
        out = set()
        for order in ORDERS:
            k, y = t, x
            for v in order:
                out.add((k, y))
                k, y = H[k][BITS.index(v)], y | v
            q = [(k, y)]
            seen = set(q)
            for k, y in q:
                for l, v in enumerate(BITS):
                    z = H[k][l], y | v
                    if z not in seen:
                        q.append(z)
                        seen.add(z)
            out.update(seen)
        return out

    for x, t in enumerate(S[0]):
        for key in walk(x, t):
            reach[key].add(x)
    choices = [set()]
    for k, W in bad:
        for u, v in combinations(W, 2):
            if all(intersections([u, v], cells)):
                continue
            choices = [
                z | f
                for z in choices
                for f in (reach[k, u], reach[k, v])
                if len(z | f) <= 2
            ]
    choices = {tuple(sorted(z)) for z in choices}
    assert all(choices)
    choices = {
        tuple(sorted((q[0], x)))
        for q in choices
        if len(q) == 1
        for x in range(512)
        if x != q[0]
    } | {q for q in choices if len(q) == 2}
    wins = []
    tested = 0
    for L in sorted(choices):
        fixed = [set() for _ in H]
        for (k, v), A in reach.items():
            if A.difference(L):
                fixed[k].add(v)
        if any(g and not all(intersections(g, cells)) for g in fixed):
            continue

        def options(x, fixed=fixed):
            for t in range(len(H)):
                if t == S[0][x]:
                    continue
                if all(
                    all(intersections(fixed[k] | {v}, cells)) for k, v in walk(x, t)
                ):
                    yield t

        from itertools import product

        for p, q in product(*map(options, L)):
            tested += 1
            r = S[0][:]
            r[L[0]], r[L[1]] = p, q
            if (
                all(
                    fixed[k] or any(j == k for x in L for j, v in walk(x, r[x]))
                    for k in range(len(H))
                )
                and not simulate(H, [r, r], None, cells)[0]
            ):
                wins.append([L, p, q])
    return [a, b, choice, len(choices), tested, wins]


def run(times, inputs):
    from multiprocessing import Pool

    tasks = []

    def record(*args):
        tasks.append(args)
        return len(tasks) - 1

    result = replay(times, inputs, record)
    with Pool(6) as pool:
        rows = pool.starmap(repair, tasks)
    result["feasible"] = [
        rows[i] if isinstance(i, int) else i for i in result["feasible"]
    ]
    return result
