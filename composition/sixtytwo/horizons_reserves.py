"""Two named old pairs, two reserves and a protected launch."""

from collections import defaultdict, deque
from itertools import combinations, permutations, product

from ..fiftyseven.horizons_levels import exchanges
from ..sixtyone.horizons_repair import Q, cases
from ._write import emit


def study(t):
    L, R = t["L"], t["R"]
    old = t["old"]
    d = len(old)
    slots = list(combinations(range(2 * d), 2))
    names = list(combinations(range(d), 2))
    options = defaultdict(list)
    census = []
    for A, B in product(
        sorted(set(combinations(L, 2))), sorted(set(combinations(R, 2)))
    ):
        if A.count(0) + B.count(0) < 2:
            continue
        X = [x for x, y in old] + list(A)
        Y = [y for x, y in old] + list(B)
        U, V = L.copy(), R.copy()
        for x, y in zip(A, B, strict=True):
            U.remove(x)
            V.remove(y)
        X.extend(U)
        labels = [{v: Q.layer(x, v, d) for v in set(Y + V)} for x in X]

        def profile(p, labels=labels):
            return tuple(labels[j][x] for j, x in enumerate(p))

        early = 0
        placed = 0
        vv = sorted(set(permutations(V)))
        for p in sorted(set(permutations(Y))):
            h = profile(p)
            if set(h) != set(range(d)):
                continue
            early += 1
            keep = tuple(i for i, (_, v) in enumerate(old) if p[i] == v)
            if len(keep) < 2:
                continue
            for z in vv:
                y = p + z
                V0 = profile(y)
                if V0.count(d) > 3:
                    continue
                if V0.count(d) > 1 and not any(
                    (
                        set(
                            w := profile(
                                y[:i] + (y[j],) + y[i + 1 : j] + (y[i],) + y[j + 1 :]
                            )
                        )
                        >= set(range(d))
                        and w.count(d) <= 1
                    )
                    for i, j in slots
                ):
                    continue
                placed += 1
                for q in combinations(keep, 2):
                    options[q].append((tuple(X), y, keep))
        census.append([A, B, early, placed])
    cache = {}

    def path(X, Y):
        labels = [{v: Q.layer(x, v, d) for v in set(Y)} for x in X]
        holders = [[i for i, v in enumerate(X) if v == x] for x in sorted(set(X))]

        def shape(y):
            return tuple(v for group in holders for v in sorted(y[j] for j in group))

        queue = deque([(Y, [])])
        seen = {shape(Y)}
        while queue:
            s, moves = queue.popleft()
            h = [r[x] for r, x in zip(labels, s, strict=True)]
            if all(h.count(j) == 2 for j in range(d)):
                return moves
            for i, j in slots:
                if X[i] == X[j] or s[i] == s[j]:
                    continue
                p = h.copy()
                p[i], p[j] = labels[i][s[j]], labels[j][s[i]]
                if p.count(d) > 1 or not set(p) >= set(range(d)):
                    continue
                v = s[:i] + (s[j],) + s[i + 1 : j] + (s[i],) + s[j + 1 :]
                r = shape(v)
                if r not in seen:
                    seen.add(r)
                    queue.append((v, [*moves, [i, j]]))
        return None

    status = []
    for q in names:
        ref = None
        for X, y, keep in sorted(options[q], key=lambda t: -len(t[2])):
            if (X, y) not in cache:
                cache[X, y] = path(X, y)
            if cache[X, y] is not None:
                ref = [X, y, keep, cache[X, y]]
                break
        status.append([q, len(options[q]), ref])
    return {
        "n": d,
        "census": census,
        "checks": status,
        "controls": [[x["reserve"], x["compulsory"], x["trace"]] for x in t["choices"]],
    }


def run():
    return {
        "boards": [study(cases(v)) for v in (False, True)],
        "centered": [[q, b, *exchanges(q, b)] for q in (2, 4, 8) for b in (1, 2)],
    }


if __name__ == "__main__":
    emit(run)
