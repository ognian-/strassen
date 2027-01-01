"""One real advancement at the deadline, including an independently matched branch."""

from collections import Counter, deque
from functools import cache
from itertools import combinations, permutations, product

from ..fiftynine import quotalift as Q
from .horizons import emit


def trial(old, L, R, choice):
    d = len(old)
    X, Y = map(list, zip(*old, strict=True))
    lateL = L.copy()
    lateR = R.copy()
    if choice is not None:
        a, b = choice
        X.append(a)
        Y.append(b)
        lateL.remove(a)
        lateR.remove(b)
    len(X)
    X.extend(lateL)
    lookup = [{r: Q.layer(x, r, d) for r in set(Y + lateR)} for x in X]
    target = [2] * d + [0]

    def profile(y):
        t = [0] * (d + 1)
        for i, b in enumerate(y):
            t[lookup[i][b]] += 1
        return t

    holders = [[j for j, s in enumerate(X) if s == x] for x in sorted(set(X))]

    def norm(y):
        w = list(y)
        for row in holders:
            for j, z in zip(row, sorted(w[i] for i in row), strict=True):
                w[j] = z
        return tuple(w)

    initial = {}
    early = 0
    legal = 0
    launches = 0
    for A in sorted(set(permutations(Y))):
        q = profile(A)
        if q[-1] or not min(q[:-1]):
            continue
        early += 1
        match = sum(1 << j for j, (_, t) in enumerate(old) if A[j] == t)
        for B in sorted(set(permutations(lateR))):
            state = A + B
            if profile(state)[d] > 3:
                continue
            legal += 1
            initial.setdefault(norm(state), []).append((match, state))

    @cache
    def choices(state):
        out = {}
        for i, j in combinations(range(len(state)), 2):
            if X[i] == X[j] or state[i] == state[j]:
                continue
            z = list(state)
            z[i], z[j] = z[j], z[i]
            p = profile(z)
            if p[d] <= 1 and min(p[:-1]):
                out[norm(z)] = [i, j]
        return out

    launches = len({z for s in initial for z in choices(s)})

    def search(j):
        seeds = {
            w: next(x for mask, x in group if j < 0 or mask >> j & 1)
            for w, group in initial.items()
            if any(j < 0 or m >> j & 1 for m, x in group)
        }
        seen = dict.fromkeys(seeds)
        queue = deque(sorted(seeds))
        while queue:
            s = queue.popleft()
            if profile(s) == target:
                path = [s]
                while seen[s]:
                    s = seen[s]
                    path.append(s)
                x = seeds[s]
                trace = [x]
                for z in reversed(path[:-1]):
                    i, r = choices(x)[z]
                    q = list(x)
                    q[i], q[r] = q[r], q[i]
                    x = tuple(q)
                    assert norm(x) == z
                    trace.append([i, r, profile(x)])
                return trace
            for z in choices(s):
                if z not in seen:
                    seen[z] = s
                    queue.append(z)
        return []

    path = search(-1)
    runs = [search(j) for j in range(d)] if path else [[]] * d
    return {
        "reserve": choice,
        "early": early,
        "legal": legal,
        "starts": len(initial),
        "launches": launches,
        "layout": X,
        "trace": path,
        "compulsory": [len(q) - 1 if q else None for q in runs],
        "compulsory_witnesses": runs,
    }


def cases(new):
    if not new:
        _, d, _, a, b = Q.chain(1)
        L, R = ([x for x, t in v for _ in range(t)] for v in (a, b))
        old = [(0, 1)] + [(3**i, 4 * 3**i) for i in range(d - 1)]
        goal = [(0, 1)] * 2 + [(1, 82), (85, 4)]
        goal += [x for i in range(1, 4) for x in ((3**i, 0), (0, 4 * 3**i))]
    else:
        d = 6
        L = [0] * 4 + [2] * 2
        R = [0] * 4 + [245] * 2
        old = [(0, 5)] + [(3**i, 4 * 3**i) for i in range(5)]
        goal = [(0, 4), (1, 5), (2, 245), (2, 245)]
        goal += [x for i in range(1, 5) for x in ((3**i, 0), (0, 4 * 3**i))]
    assert Counter(Q.layer(x, y, d) for x, y in goal) == dict.fromkeys(range(d), 2)
    assert Counter(x for x, y in goal) == Counter(L + [x for x, y in old])
    assert Counter(y for x, y in goal) == Counter(R + [y for x, y in old])
    return {
        "old": old,
        "L": L,
        "R": R,
        "target": goal,
        "choices": [
            trial(old, L, R, z)
            for z in [None, *product(sorted(set(L)), sorted(set(R)))]
        ],
    }


def run():
    return [cases(False), cases(True)]


if __name__ == "__main__":
    emit(run)
