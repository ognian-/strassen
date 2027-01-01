"""Travel for six distance-three cuts, allowing both orientations at every visit."""

from collections import deque
from itertools import permutations

from ..fiftynine.addressjets import old
from ._write import emit


def run():
    cases = [q[1:] for q, _ in old(65, "horizons_travel")["rows"] if not q[0]]
    pop = list(permutations(range(6)))
    ix = {w: i for i, w in enumerate(pop)}
    steps = [[ix[(*w[:j], w[j + 1], w[j], *w[j + 2 :])] for j in range(5)] for w in pop]
    cuts = [
        {min(t, 63 - t) for n in range(1, 5) for t in [sum(1 << j for j in w[:n])]}
        for w in pop
    ]

    def distance(groups):
        ready = [sum(1 << i for i, G in enumerate(groups) if G in z) for z in cuts]
        paths = {}
        D = deque()
        for i, k in enumerate(ready):
            if k:
                paths[i, k] = (i, ())
                D.append((i, k))
        while D:
            i, k = D.popleft()
            if k == (1 << len(groups)) - 1:
                return paths[i, k]
            start, moves = paths[i, k]
            for j, h in enumerate(steps[i]):
                y = h, k | ready[h]
                if y not in paths:
                    paths[y] = (start, moves + (j,))
                    D.append(y)

    return [[q, distance(q)] for q in cases]


if __name__ == "__main__":
    emit(run)
