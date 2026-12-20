"""Two missing labels, resets, actual response bits and ordered-current replay."""

from functools import cache
from itertools import combinations, product
from time import perf_counter

from ..chiral_pilot import bracket, matrix
from ..twentytwo import chiral as c

WEIGHTS = {7: (1, 2, 14, 17, 31, 36, 42), 8: (1, 2, 8, 13, 27, 44, 57, 59)}
INF = 10**6


def states(n, k):
    return tuple(s for s in range(1 << n) if s.bit_count() == k)


def heights(n, k):
    w = WEIGHTS[n + 2]
    base = (w[-1] - w[0]) * 2 ** (n - k) * 3**k
    return tuple(1 + (base * 2**h // 3**h).bit_length() for h in range(k + 1))


def adaptive(n, k):
    root = states(n, k)
    bits = heights(n, k)
    assert bits[-1] >= (n - 2) * (bits[0] - bits[-1])
    blocks = range(1, 1 << n)
    hits = [[(x & m).bit_count() for x in range(1 << n)] for m in range(1 << n)]
    bad = (INF, 0, False)

    @cache
    def partitions(E):
        opts = []
        for m in blocks:
            split = [[] for _ in range(k + 1)]
            for s in E:
                split[hits[m][s]].append(s)
            groups = tuple((h, tuple(part)) for h, part in enumerate(split) if part)
            if len(groups) > 1:
                opts.append((m, groups))
        return opts

    @cache
    def solve(E, T, d, r):
        if len(E) <= 1:
            return ((0, 0, False),) * 2
        if d == 0 or len(E) > (k + 1) ** d:
            return bad, bad
        if r == 0 and len({s & ~T for s in E}) < len(E):
            return bad, bad
        u = hits[T][E[0]]
        best = [bad, bad]
        for m, groups in partitions(E):
            for fresh in (False, True):
                if ((m & T) and not fresh) or (fresh and (not T or not r)):
                    continue
                after = m if fresh else m | T
                worst = [0, 0]
                for h, G in groups:
                    a, b = solve(G, after, d - 1, r - fresh)
                    if a[0] == INF:
                        break
                    worst[0] = max(worst[0], a[0])
                    worst[1] = max(worst[1], b[0] + 3 * fresh + h * h + bits[h if fresh else u + h])
                else:
                    for i in range(2):
                        best[i] = min(best[i], (worst[i] + m.bit_count(), m, fresh))
        return tuple(best)

    answers = []
    for r in range(n - 1):
        for d in range(1, n):
            data = solve(root, 0, d, r)
            if data[0][0] < INF:
                break
        assert data[0][0] < INF
        row = dict(depth=d, resets=r)
        for i, name in enumerate(("labels", "mixed")):
            paths = []
            for s in root:
                E, T, q, left, path = root, 0, d, r, []
                while len(E) > 1:
                    _, m, fresh = solve(E, T, q, left)[i]
                    assert m and (fresh or not T & m)
                    q -= 1
                    left -= fresh
                    T = m if fresh else T | m
                    path.append((m, fresh))
                    E = tuple(x for x in E if hits[m][x] == hits[m][s])
                    assert len({hits[T][x] for x in E}) == 1
                assert E == (s,) and left >= 0
                paths.append(tuple(path))
            row[name] = replay(n, k, paths)
            assert row[name][name] == data[i][0]
        answers.append(row)
    for r in (solve, partitions):
        r.cache_clear()
    return answers


def fixed(n, k):
    """Enumerate columns up to relabelling within each ordered partition into epochs."""
    root = states(n, k)
    bits = heights(n, k)
    answer = []

    @cache
    def layer(d, r):
        tested = good = 0
        best = [(INF, ()), (INF, ())]
        for cuts in combinations(range(1, d), r):
            epochs = [range(a, b) for a, b in zip((0, *cuts), (*cuts, d))]
            options = sorted(
                sum(block)
                for block in product(*[[0] + [1 << i for i in epoch] for epoch in epochs])
            )
            for chosen in combinations(options, n):
                tested += 1
                # A base (k+1) sum stores the entire count signature without carries.
                digits = [sum((k + 1) ** j for j in c.indices(x)) for x in chosen]
                if len({sum(digits[j] for j in c.indices(x)) for x in root}) != len(root):
                    continue
                masks = [sum(1 << j for j, x in enumerate(chosen) if x >> i & 1) for i in range(d)]
                if not all(masks):
                    continue
                good += 1
                labels = sum(m.bit_count() for m in masks)
                path = tuple((m, i in cuts) for i, m in enumerate(masks))
                best[0] = min(best[0], (labels, path))
                estimate = labels + 3 * r + d * bits[-1]
                if estimate > best[1][0]:
                    continue
                worst = 0
                for s in root:
                    cost = labels + 3 * r
                    u = 0
                    for m, fresh in path:
                        h = (m & s).bit_count()
                        u = h if fresh else u + h
                        cost += bits[u] + h * h
                    worst = max(worst, cost)
                best[1] = min(best[1], (worst, path))
        return best, tested, good

    for r in range(n - 1):
        trials = []
        for d in range(1, n):
            totals = [layer(d, a) for a in range(min(r, d - 1) + 1)]
            tried = sum(t for b, t, g in totals)
            good = sum(g for b, t, g in totals)
            trials.append((d, tried, good))
            if good:
                break
        assert good
        row = dict(resets=r, depth=d, trials=trials)
        for i, name in enumerate(("labels", "mixed")):
            cost, path = min(v[i] for v, t, g in totals)
            row[name] = replay(n, k, [path] * len(root))
            assert row[name][name] == cost
        answer.append(row)
    return answer


@cache
def direct(n, key):
    """Independent literal evaluation on every nonempty owner assignment."""
    w = WEIGHTS[n + 2]
    D, i, j = key
    total = 0
    rest = list(c.indices(D & ~(1 << i | 1 << j)))
    for t in range(1 << (n + 2)):
        if D & ~t:
            continue
        u = t
        while u:
            r = bracket(matrix(t, u, i), matrix(t, u, j))
            if r[1]:
                for z in rest:
                    r = bracket(r, matrix(t, u, z))
                total += r[1] * sum(w[x] for x in c.indices(u))
            u = (u - 1) & t
    assert total == c.read(w, key)
    return total


def replay(n, k, paths):
    outcomes = set()
    loads = []
    for S, path in zip(states(n, k), paths, strict=True):
        D = ((1 << (n + 2)) - 1) ^ (S << 1)
        start = key = (D, n + 1, 0)
        sig = [direct(n, start)]
        reverse = (D, 0, n + 1)
        shadow = reverse
        labels = resets = bits = bias = 0
        T = 0
        for m, fresh in path:
            if fresh:
                key, shadow, T = start, reverse, 0
                resets += 1
            assert not m & T
            T |= m
            for z in c.indices(m):
                key = c.attach(key, z + 1, False)
                shadow = c.attach(shadow, z + 1, True)
            labels += m.bit_count()
            v = direct(n, key)
            assert direct(n, shadow) == (-1) ** (1 + T.bit_count()) * v
            sig.append(v)
            bits += v.bit_length() + 1
            bias += (m & S).bit_count() ** 2
        outcomes.add(tuple(sig))
        loads.append([labels, labels + 3 * resets + bits + bias, bits, bias, resets])
    assert len(outcomes) == len(paths)
    return dict(
        labels=max(t[0] for t in loads), mixed=max(t[1] for t in loads), loads=loads, paths=paths
    )


def run(times, inputs):
    result = []
    for n, k in product((5, 6), (1, 2)):
        t = perf_counter()
        tree = adaptive(n, k)
        times[f"a{n}/{k}"] = perf_counter() - t
        t = perf_counter()
        words = fixed(n, k)
        times[f"f{n}/{k}"] = perf_counter() - t
        assert tree[-1]["depth"] == c.adaptive(n, k)["depth"]
        assert tree[-1]["labels"]["labels"] == c.adaptive(n, k)["labels"]
        if k == 1:
            from math import comb

            for r, t in enumerate(tree):
                d = t["depth"]
                assert (
                    sum(comb(d - 1, j) for j in range(r + 2))
                    < n
                    <= sum(comb(d, j) for j in range(r + 2))
                )
        for a, b in zip(tree, words):
            assert a["depth"] <= b["depth"]
            if a["depth"] == b["depth"]:
                assert all(a[t][t] <= b[t][t] for t in ("labels", "mixed"))
        result.append(
            dict(weights=WEIGHTS[n + 2], n=n, k=k, bits=heights(n, k), adaptive=tree, fixed=words)
        )
    return result
