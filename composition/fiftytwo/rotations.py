"""Adversarial expiry after selecting the spare records."""

from itertools import combinations

from ..fortyfive.rotations import run as panels


def solve(sets, tags, parents, rent, prices):
    wrap = 8

    from functools import cache

    @cache
    def step(j, state, spare, expiry):
        old, token = state
        t = (j + 1) % len(sets)
        before = sets[j] | set(old)
        after = sets[t] | set(spare)
        keep = before & after
        memo = {h[2]: h for h in tags[j]}
        if token:
            memo.update(token)

        for y in expiry:
            memo.pop(y, None)

        def valid(h):
            return not h or h[2] in keep and memo.get(h[2]) == h and valid(h[0])

        memo = {x: h for x, h in memo.items() if valid(h)}
        missed = []
        for h in sorted(tags[t], key=lambda h: len(str(h))):
            a, x, y, _m = h
            if y not in keep and (not x or memo.get(x) == a):
                memo[y] = h
            if memo.get(y) != h:
                assert not x or memo.get(x) == a
                missed.append(y)
                memo[y] = h
        return (
            (spare, tuple((x, memo[x]) for x in spare if x in memo)),
            len(after - before),
            missed,
        )

    options = [
        [
            q
            for k in range(3)
            for q in combinations(sorted(parents - sets[(j + 1) % len(sets)]), k)
        ]
        for j in range(len(sets))
    ]
    starts = {((), ())}

    layers = [starts]
    graph = []
    for index, L in enumerate(options):
        j = index % len(sets)
        stage = {}
        after = set()
        for u in layers[-1]:
            actions = []
            for x in L:
                effects = set()
                for expiry in (
                    [y for n in range(3) for y in combinations(sorted(parents), n)]
                    if j % wrap == wrap - 1
                    else [()]
                ):
                    v, d, z = step(j, u, x, expiry)
                    after.add(v)
                    effects.add(
                        (v, d * prices[j] + len(z) + rent * len(x), len(expiry))
                    )
                actions.append(effects)
            stage[u] = actions
        graph.append(stage)
        layers.append(after)
        if index == len(options) - 1 and not after <= starts:
            starts.update(after)
            # Second pass closes reachable states at the seam.
            options.extend(options[: len(sets)])
    graph = graph[-len(sets) :]
    assert set(graph[0]) >= after

    def apply(value):
        for stage in reversed(graph):
            value = {
                (u, b): min(
                    max(price + value[v, b - d] for v, price, d in effects if d <= b)
                    for effects in actions
                )
                for u, actions in stage.items()
                for b in range(3)
            }
        return value

    init = {(u, b): 0 for u in graph[0] for b in range(3)}
    history = [init]
    for h in range(1, 12):
        history.append(apply(history[-1]))
        delta = {history[-1][u, 0] - history[-2][u, 0] for u in graph[0]}
        if len(delta) == 1:
            break
    assert len(delta) == 1
    rate = delta.pop()
    clean = h - 1
    # Excess paid by a clean-optimal policy with one adversarial deletion.
    # Translation by the rate has been removed. Find the smallest D with
    # g(u)+b D superharmonic simultaneously in all three budget layers.
    g = {u: history[clean][u, 0] - clean * rate for u in graph[0]}

    def potential(d):
        return {(u, b): g[u] + d * b for u, b in init}

    def upper(d):
        Z = potential(d)
        V = apply(Z)
        return all(V[k] - rate <= v for k, v in Z.items())

    # Only existence of this super-solution is used in the proof.
    D = 0
    while not upper(D) or any(
        v > potential(D)[k] + clean * rate for k, v in history[clean].items()
    ):
        D += 1
        assert D < 128

    def norm(h):
        if h >= len(history):
            history.append(apply(history[-1]))
        return {k: x - h * rate for k, x in history[h].items()}

    top = potential(D)
    records = []
    h = clean
    for b in (1, 2):
        for j in range(h, h + 10):
            U = norm(j)
            V = norm(j + 1)
            if all(U[u, b] <= V[u, b] for u in graph[0]):
                break
        else:
            raise AssertionError
        space = sum(top[u, b] - U[u, b] for u in graph[0])
        assert all(g[u] <= U[u, b] <= top[u, b] for u in graph[0])
        h = j
        while U != V:
            if all(U[u, b] == V[u, b] for u in graph[0]):
                break
            assert h < j + space and all(
                U[u, b] <= V[u, b] <= top[u, b] for u in graph[0]
            )
            h += 1
            U, V = V, norm(h + 1)
        records.append([j, space, h])
    assert norm(h) == norm(h + 1)
    return [len(starts), clean, D, records, h, rate]


def series(tasks):
    # Same eight dates per half. Change the second ordering or the price
    # of its seams without changing rent or available keys.
    z = []
    for a, b in tasks:
        A, B, P, r, c = a
        U, V, Q, s, d = b
        assert P == Q and r == s and A[0] == U[0] and B[0] == V[0]
        z.append(solve(A + U, B + V, P, r, c + d))
    return z


def run(times, inputs):
    from multiprocessing import Pool

    from .common import old

    tasks = []

    def record(*args):
        tasks.append(args)
        return [0, 0, 0]

    rows = panels(times, inputs, solver=record)
    out = []
    for j in range(len(rows)):
        i = j // 18 * 18
        out.append(
            [
                (tasks[j], tasks[k])
                for k in (
                    j,
                    i + (j - i + 6) % 18,
                    i + (j - i + 3) % 6 + 6 * ((j - i) // 6),
                )
            ]
        )
    with Pool(5) as pool:
        results = pool.map(series, out, chunksize=1)
    for k, (x, y) in enumerate(zip(old("rotations"), results, strict=True)):
        assert x[1][1][-1] == y[0][-1] and x[1][1][1][0] == y[0][-2], k
    return results
