"""Replay all completable incoming histories. Execute optimal suffixes only."""

from collections import Counter, defaultdict
from functools import cache, reduce
from operator import xor

from ..fiftythree._readiness import Gates


class Lights(Gates):
    def __init__(self):
        super().__init__()
        self.next = defaultdict(dict)
        for x, i, y in self.edges:
            self.next[x][i] = y
        self.H = [[(i, (), x) for i, x in enumerate(self.seed)]]
        for _ in range(3):
            self.H.append(
                [
                    (s, (*w, j), y)
                    for s, w, x in self.H[-1]
                    for j, y in self.next[x].items()
                ]
            )
        self.base = self.seed[0] | self.seed[1]
        self.axes = sorted({j for _, w, _ in self.H[3] for j in w})
        self.name = dict(zip(self.axes, "abcdefghijklmno", strict=True))
        self.letter = {v: k for k, v in self.name.items()}
        self.dates = [sorted({x for _, _, x in h}) for h in self.H]
        self.classes = [Counter(self.word(x) for x in A) for A in self.dates]
        assert all(len({self.ready[x] for x in B}) == len(B) for B in self.dates)
        self.resume = cache(self.resume)
        self.solvepaid = cache(self.solvepaid)

    def word(self, x):
        missing = self.base ^ x
        return ("a" if all(missing >> i & 1 for i in [20, 23]) else "") + "".join(
            self.name[i] for i in self.axes if missing >> i & 1 and i not in (20, 23)
        )

    def resume(self, x):
        if not x:
            return ()
        i = min(self.good[x])
        return (i, *self.resume(self.good[x][i]))

    def solvepaid(self, limits):
        """Feasibility with individual remaining depths. Allow common, optimal free moves."""
        if min(d for _, d in limits) < 0:
            return None
        if len(limits) == 1:
            return ("run", self.resume(limits[0][0]))
        depth = max(d for _, d in limits)
        if sum(1 << (depth - d) for _, d in limits) > 1 << depth:
            return None
        B = tuple(x for x, d in limits)
        d = dict(limits)
        moves, cuts = self.beliefs(B)
        for i, A, C in cuts:
            U = self.solvepaid(tuple((x, d[x] - 1) for x in A))
            if U is None:
                continue
            V = self.solvepaid(tuple((x, d[x] - 1) for x in C))
            if V is not None:
                return ("ask", i, U, V)
        for i, Y in moves:
            W = self.solvepaid(
                tuple((y, b) for y, (_, b) in zip(Y, limits, strict=True))
            )
            if W is not None:
                return ("do", i, W)
        return None

    def trace(self, x, t):
        start = x
        path = []
        questions = []
        while t[0] != "run":
            if t[0] == "do":
                path.append(t[1])
                x = self.good[x][t[1]]
                t = t[2]
            else:
                questions.append(t[1])
                t = t[3 - self.bit(x, t[1])]
        for j in t[1]:
            path.append(j)
            x = self.good[x][j]
        assert not x and len(path) == start.bit_count()
        return questions, path

    def buy(self, initial, width, table, horizon, default=None):
        """A single deterministic update table. No date or gate history in the key."""
        transitions = {}
        prices = [len(set(initial)) > 1, width]
        bill = 8 * int(prices[0]) + width
        worst = 0
        stats = []
        served = []
        used = defaultdict(set)
        for d, h in enumerate(self.H):
            if d > horizon:
                break
            histories = []
            groups = defaultdict(dict)
            for s, w, x in h:
                c = initial[s]
                flips = 0
                state = self.seed[s]
                for j in w:
                    state = self.next[state][j]
                    y = table(c, j)
                    assert 0 <= y < (1 << width)
                    assert transitions.setdefault((c, j), y) == y
                    flips += (c ^ y).bit_count()
                    c = y
                used[x].add(c)
                assert state == x
                groups[c][x] = max(groups[c].get(x, 0), flips)
                histories.append((c, x, flips))
            if not d:
                continue
            D = {}
            for c, B in groups.items():
                lo = max(B.values())
                while (
                    t := self.solvepaid(
                        tuple(sorted((x, (lo - p) // 8) for x, p in B.items()))
                    )
                ) is None:
                    lo += 1
                    assert lo < 200
                worst = max(worst, lo)
                D[c] = t
            vals = []
            for c, x, f in histories:
                queries, _path = self.trace(x, D[c])
                vals.append((f, len(queries), f + 8 * len(queries)))
            stats.append(
                [
                    len(h),
                    len(self.dates[d]),
                    len(groups),
                    max(map(len, groups.values())),
                    [max(v) for v in zip(*vals)],
                    [sum(v) for v in zip(*vals)],
                ]
            )
            served.append(sorted([c, list(groups[c].items()), t] for c, t in D.items()))
        assert max(len(S) for S in used.values()) == 1
        assert worst == max(k[4][2] for k in stats)
        # Follow the same policy after the third cut, retaining every possible
        # register on every reachable vertex. No policy randomness at a merge.
        seen = defaultdict(set)
        for x, c in zip(self.seed, initial):
            seen[x].add(c)
        visits = 0
        for x in sorted(self.nodes, key=int.bit_count, reverse=True):
            assert seen[x]
            for j, y in self.next[x].items():
                for c in seen[x]:
                    v = table(c, j)
                    assert 0 <= v < (1 << width)
                    if default:
                        assert v == default(c, j) or (c, j) in transitions
                    seen[y].add(v)
                    visits += 1
        assert all(seen[x] == used[x] for x in used)
        counts = Counter(len(M) for M in seen.values())
        return {
            "price": bill + worst,
            "width": width,
            "init": initial,
            "queries": served,
            "dates": stats,
            "steps": len(transitions),
            "graph": [len(seen), visits, sorted(counts.items())],
        }

    def xortable(self, M):
        W = {self.letter[c]: v for c, v in M.items()}
        W[23] = W[20]
        return lambda z, i: z ^ W.get(i, 0)


def value(W, w):
    return reduce(xor, (W[x] for x in w), 0)
