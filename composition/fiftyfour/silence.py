"""When can a first return become visible? Independent projected test."""

from collections import Counter, defaultdict, deque
from functools import cache
from itertools import pairwise, product

from ..fortyfive.exchange import e
from .common import old

SIG = (1, -1, 2, -2)


@cache
def atlas():
    A, _ = e.blocks("late1")

    # Different representation from the native code: label coordinates
    # are ordinary triples and edges are read in the forward direction.
    def step(state, t):
        i, x, y = state
        if abs(t) == 1:
            return A[i][1 + y], (x - t * y) % 3, y
        return A[i][1 + x], x, (y - t // 2 * x) % 3

    states = [
        (i, x, y)
        for i in range(len(A))
        for x, y in product(range(3), repeat=2)
        if x or y
    ]
    rev = defaultdict(list)
    for s in states:
        for t in SIG:
            rev[step(s, t)].append((t, s))
    assert len(rev) == len(states) and all(len(r) == 4 for r in rev.values())
    way = {s: () for s in states if A[s[0]][0]}
    Q = deque(way)
    while Q:
        s = Q.popleft()
        for t, u in rev[s]:
            if u not in way:
                way[u] = (t, *way[s])
                Q.append(u)
    initial = states[:8]
    assert all(len(way[s]) == 28 for s in initial)
    return A, states, initial, step, way


@cache
def earliest(w):
    _, _, I, step, way = atlas()
    for t in w:
        I = [step(s, t) for s in I]
    return tuple((len(way[s]), way[s]) if s in way else (255, None) for s in I)


def paths(case):
    g = e.graph(case)
    r = g["root"]
    neigh = defaultdict(list)
    for a, b, q in e.edges(case):
        assert q[1] == 1
        neigh[a].append(b)
    S = [(r,)]
    for _ in range(5):
        S = [(*p, y) for p in S for y in neigh[p[-1]] if len(p) < 2 or y != p[-2]]
    assert sorted(S) == S and len(S) == 3750
    labels = g["labels"]
    for p in S:
        for j, b in enumerate(x for x in neigh[p[-1]] if x != p[-2]):
            P = (*p, b)
            W = tuple(labels[u, v][case[2]] for u, v in pairwise(P))
            yield int(j > 0), P, W


def lower(case):
    C = [Counter(), Counter()]
    first = [{}, {}]
    for j, p, w in paths(case):
        if p[0] in p[1:]:
            C[j][0] += 1
            continue
        d, v = min(earliest(w))
        assert v is not None
        C[j][6 + d] += 1
        first[j].setdefault(6 + d, [list(p), list(w), list(v)])
    return [[sorted(g.items()), sorted(u.items())] for g, u in zip(C, first)]


def run(times, inputs):
    A, states, I, step, way = atlas()
    S = set(I)
    live = []
    for h in range(34):
        hits = sum(bool(A[s[0]][0]) for s in S)
        live.append([h, len(S), hits])
        assert bool(hits) == (h >= 28)
        S = {step(s, t) for s in S for t in SIG}
    allwords = Counter()
    for w in product(SIG, repeat=6):
        d, v = min(earliest(w))
        allwords[6 + d] += 1
        Z = e.old.reading("late1", (*w, *v))
        assert e.old.selections(Z) == (True, True)
    cases = []
    for case, n, _ in old("exchange"):
        cases.append([case, n, lower(tuple(case))])
    return {
        "signs": sorted(Counter(row[0] for row in A).items()),
        "states": len(states),
        "distance": sorted(
            Counter(len(way[s]) if s in way else -1 for s in states).items()
        ),
        "layers": live,
        "free": sorted(allwords.items()),
        "graphs": cases,
    }
