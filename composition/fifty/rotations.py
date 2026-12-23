"""Adversarial expiry after selecting the spare records."""

from itertools import combinations

from ..fortyfive.rotations import run as panels


def solve(sets, tags, parents, rent, prices):
    wrap = len(sets)
    sets = sets * 2
    tags = tags * 2
    prices = prices * 2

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
                    if j in (wrap - 1, len(sets) - 1)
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
    value = dict.fromkeys(graph[0], 0)
    history = [value]
    for k in range(1, 33):
        value = {(u, b): v for u, v in value.items() for b in range(3)}
        for stage in reversed(graph):
            value = {
                (u, b): min(
                    max(price + value[v, b - d] for v, price, d in effects if d <= b)
                    for effects in actions
                )
                for u, actions in stage.items()
                for b in range(3)
            }
        value = {u: x for (u, b), x in value.items() if b == 2}
        for h, old in enumerate(history):
            delta = {value[u] - old[u] for u in old}
            if len(delta) == 1:
                return [len(starts), [h, k], delta.pop()]
        history.append(value)
    raise AssertionError


def run(times, inputs):
    from multiprocessing import Pool

    tasks = []

    def record(*args):
        tasks.append(args)
        return [0, 0, 0]

    rows = panels(times, inputs, solver=record)
    with Pool(4) as worker:
        results = worker.starmap(solve, tasks, chunksize=1)
    return [r[:-3] + z[:3] for r, z in zip(rows, results, strict=True)]
