"""Every minimal priority exclusion through four jobs under public windows."""

from collections import Counter, defaultdict
from functools import reduce
from itertools import combinations, permutations, product
from operator import or_

from ._write import emit
from .choiceswindows import fork, solve


def allsets(n):
    F = fork(n)
    P, G, _W, _A, maps = F
    edges = defaultdict(list)
    for x in range(len(P)):
        if G >> x & 1:
            continue
        for y in sorted({m[x] for m in maps}):
            f = sum(1 << i for i, m in enumerate(maps) if m[x] == y)
            edges[f].append((x, y))
    rename = [
        [P.index(tuple(p[j] for j in (0, *order))) for p in P]
        for order in permutations(range(1, n))
    ]
    full = (1 << len(maps)) - 1
    counts = Counter()
    for k in range(1, len(maps) + 1):
        for S in combinations(edges, k):
            if reduce(or_, S) != full or any(
                reduce(or_, set(S) - {x}, 0) == full for x in S
            ):
                continue
            for choices in product(*(edges[s] for s in S)):
                key = min(
                    tuple(sorted((r[x], r[y]) for x, y in choices)) for r in rename
                )
                counts[key] += 1
    answer = []
    for key, v in counts.items():
        result = solve(F, [(G ^ (1 << y)) | (1 << x) for x, y in key])
        answer.append([key, v, result])
    return answer


def run():
    return [allsets(n) for n in (3, 4)]


if __name__ == "__main__":
    emit(run)
