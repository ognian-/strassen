"""Sharp temporary purchases on every pair. Lock right progress at actual left events."""

from collections import Counter
from functools import cache
from itertools import combinations, pairwise, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..fiftyfour._cubics import recipe
from ..fiftyfour._serialports import Physical, orientation
from ..fiftyfour._vertex import local, ports, setup
from ..fiftyfour.common import past
from ..fiftythree.barriers import loads


def ids(m):
    return [i for i in range(m.bit_length()) if m >> i & 1]


def total(words):
    u = 0
    for z in words:
        u |= z
    return u


def marked():
    B, M = local(1, 3)
    assert M[0] == 1024
    with TemporaryDirectory() as d:
        target = Path(d) / "erase"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wno-return-type",
                str(Path(__file__).with_name("_muteport.cpp")),
                "-o",
                str(target),
            ]
        )
        count = int(
            check_output([str(target)], input=" ".join(map(str, B + M)), text=True)
        )
    assert count == 3379730
    table = [x for x, s in setup(1, 3)[2]]
    assert table == [0, 1, 2, 2, 2, 2, 1, 0]
    # At charge smaller than the number of issued marks, the erased
    # right marker is already on the full side, including at every superset.
    cert = []
    for z in range(1, 8):
        if table[z] >= z.bit_count():
            continue
        sizes = Counter()
        for k in range(z.bit_count()):
            for cut in combinations(range(36), k):
                live = sum(1 << j for j in cut)
                used = total(M[i] for i in ids(z))
                while True:
                    more = used | total(t for t in B + M if used & ~live & t)
                    if more == used:
                        break
                    used = more
                left = total(t for t in B + M if not used & ~live & t)
                sizes[(left & ~1024).bit_count()] += 1
        assert max(sizes) < 16
        cert.append([z, sorted(sizes.items())])
    return {"rejected": count, "remaining": cert}


def switch(P, i):
    return (*P[:i], P[i + 1], P[i], *P[i + 2 :])


class Board:
    def __init__(self):
        doc = past(54, "gapprices")["graphs"][1]
        self.edges = [tuple(e) for e in doc["edges"]]
        self.original = doc["routes"][-1]["replay"]
        self.order = tuple(
            j + (16 if q == "block" else 0) for q, j, t in self.original["commands"]
        )
        slots = ports(self.edges)[1]
        self.ports = [slots[j // 16, j % 16] for j in range(32)]

        self.star = [sum(1 << i for i in q) for q in self.ports]
        self.right = self.star[16:]
        self.moves = [
            tuple((1 << u) | extra for u in S[1:] for extra in (0, 1 << S[0]))
            for S in self.ports[:16]
        ] + [(0, m) for m in self.right]
        self.start = [None] * 32
        for v, (_, _, z) in zip(self.order, self.original["commands"], strict=True):
            self.start[v] = self.moves[v][
                int(z)
                if v >= 16
                else (z[1] if z[0] == 0 else z[0]) * 2 - 2 + int(z[0] == 0)
            ]
        self.mu = cache(self._mu)

    def cut(self, P):
        z = 0
        for x in P:
            z ^= self.star[x]
        return z

    def cross(self, P, i, paid=0):
        s = self.cut(P[:i])
        x, y = P[i : i + 2]
        base = 32 + 2 * ((x < 16) + (y < 16))
        return min(
            (base + ((s ^ u ^ v) & ~paid).bit_count(), j, k, (s ^ u ^ v) & ~paid)
            for j, u in enumerate(self.moves[x])
            for k, v in enumerate(self.moves[y])
        )

    def _mu(self, S, X, paid=0):
        return min(
            sum(0 < t & m & ~paid < m & ~paid for m in self.right)
            for q in product(*(self.moves[x] for x in X))
            for t in [S | sum(q)]
        )

    def closure(self, P, cap, paid=0):
        # Projection to first private events. Any actual swap has a corner
        # attaining both one-vertex lower bounds.
        L = tuple(x for x in P if x < 16)
        seen = {L}
        todo = [L]
        for w in todo:
            S = 0
            for i, x in enumerate(w[:-1]):
                t = switch(w, i)
                if (
                    t not in seen
                    and self.mu(S, tuple(sorted(w[i : i + 2])), paid) <= cap - 36
                ):
                    todo.append(t)
                    seen.add(t)
                S |= self.star[x]
        return seen

    def labels(self, P, x, h):
        # At a fixed first-private context, keep the full/empty side of
        # each erased right graph. A transition can use one high marker.
        A = P[: P.index(x)]
        S = sum(self.star[t] for t in A if t < 16)
        D = sum(self.star[t] for t in A if t >= 16)
        seen = {D}
        todo = [D]
        for y in todo:
            for m in self.right:
                z = y ^ m
                if (
                    z not in seen
                    and 34
                    + min(
                        (v ^ S ^ t).bit_count() for v in (y, z) for t in self.moves[x]
                    )
                    <= h
                ):
                    seen.add(z)
                    todo.append(z)
        return seen

    def witness(self, P, j, steps, paid):
        w = P
        peak = 0
        for i in steps:
            peak = max(peak, self.cross(w, i, paid)[0])
            w = switch(w, i)
        assert w == switch(P, j)
        return peak

    def endpoint(self, P):
        return max(
            16 + 2 * (v < 16) + (self.cut(P[:i]) ^ self.start[v]).bit_count()
            for i, v in enumerate(P)
        )

    def exterior(self):
        # Certificate of two disjoint cycles, or the common private right.
        G = [[] for i in range(32)]
        for a, b in self.edges:
            G[a].append(b + 16)
            G[b + 16].append(a)

        def path(a, b, exclude, edge=None):
            visit = {a: (a,)}
            todo = [a]
            for u in todo:
                if u == b:
                    return visit[u]
                for v in G[u]:
                    if v not in visit and v not in exclude and {u, v} != edge:
                        todo.append(v)
                        visit[v] = visit[u] + (v,)

        for a in range(16):
            p, q = G[a][1:]
            for u, v in self.edges:
                if u != a:
                    assert path(p, q, {a}, {u, v + 16})
        two = []
        shared = []
        for a, b in combinations(range(16), 2):
            u, v = G[a][1:]
            p, q = G[b][1:]
            if common := {u, v} & {p, q}:
                shared.append([a, b, sorted(common)])
                continue
            todo = [(u,)]
            for P in todo:
                if P[-1] == v:
                    if Q := path(p, q, {a, b, *P}):
                        two.append([[a, *P], [b, *Q]])
                        break
                    continue
                todo.extend([(*P, z) for z in G[P[-1]] if z not in {*P, a, b, p, q}])
            else:
                raise AssertionError
        assert len(two) == 108 and len(shared) == 12
        return {"disjoint": two, "share": shared}

    def opening(self):
        # All first-pair directional lower bounds are independent of
        # exterior interleaving. Every displayed pair appears once.
        summary = Counter()
        wall = Counter()
        private = Counter()
        hooks = []
        tight = []
        endpoint = 0
        maximum = 0
        for x, y in combinations(range(32), 2):
            P = (x, y, *(j for j in self.order if j not in {x, y}))
            for U in (P, switch(P, 0)):
                maxcut = max(self.cut(U[:k]).bit_count() for k in range(33))
                endpoint = max(endpoint, maxcut)
                maximum = max(maximum, self.endpoint(U))
            base = 32 + 2 * ((x < 16) + (y < 16))
            h, _j, _k, D = self.cross(P, 0)
            assert h == base + (x < 16) + (y < 16)
            summary[base, h] += 1
            if x < 16 and y < 16:
                T = self.star[x] | self.star[y]
                if (x, y) != (12, 15):
                    z = P[2]
                    assert z < 16
                    # Until the first swap touching these three left events
                    # all right markers at z remain on the initial side.
                    threshold = min(
                        34 + ((T | u) & ~m).bit_count() + int(0 < (T | u) & m < m)
                        for u in self.moves[z]
                        for m in self.right
                    )
                    wall[threshold] += 1
                    assert threshold >= 38
                    eligible = sorted(self.ports[x][1:] + self.ports[y][1:])
                    if threshold == 38:
                        for e in range(48):
                            if e in eligible:
                                continue
                            paid = 1 << e
                            best = min(
                                34
                                + ((T | u) & ~m & ~paid).bit_count()
                                + int(0 < (T | u) & m & ~paid < m & ~paid)
                                for u in self.moves[z]
                                for m in self.right
                            )
                            if best <= 37:
                                states = self.closure(P, 37, paid)
                                assert all(w.index(x) < w.index(y) for w in states)
                                tight.append([x, y, z, e, len(states)])
                else:
                    # For the one suffix beginning with a right block instead,
                    # project all 49 purchase locations to left orders.
                    eligible = []
                    for choice in range(-1, 48):
                        paid = (1 << choice) if choice >= 0 else 0
                        valid = any(
                            w.index(x) > w.index(y) for w in self.closure(P, 37, paid)
                        )
                        if valid:
                            assert not any(
                                w.index(x) > w.index(y)
                                for w in self.closure(P, 36, paid)
                            )
                            eligible.append(choice)
                            if self.cross(P, 0, paid)[0] > 37:
                                moves = {
                                    17: (2, 1, 0, 1, 0, 1, 2),
                                    43: (1, 0, 1, 0, 1),
                                }[choice]
                                assert self.witness(P, 0, moves, paid) == 37
                                hooks.append([choice, moves])
                    assert eligible == [17, 37, 38, 43, 46, 47]
                assert all(
                    self.cross(P, 0, 1 << i)[0] == 37 or i in [x[0] for x in hooks]
                    for i in eligible
                )
                private[len(eligible)] += 1
            # At the head the central grid has at most two waiting edges.
            assert len(ids(D)) == h - base and self.cross(P, 0, D)[0] == base
        assert maximum <= 32
        return {
            "pairs": sorted(summary.items()),
            "locked": sorted(wall.items()),
            "ties": tight,
            "locations": sorted(private.items()),
            "extra": hooks,
            "end_boundary": endpoint,
            "maximum": maximum,
        }

    def nearby(self):
        P = self.order
        C = {h: self.closure(P, h) for h in range(34, 39)}
        assert len(C[36]) == 1
        data = []
        for i, (a, b) in enumerate(pairwise(P)):
            fee, u, v, q = self.cross(P, i)
            h = fee - 1
            number = 0
            if b < 16 and a < 16:
                assert all(w.index(a) < w.index(b) for w in C[h])
            elif min(a, b) < 16:
                x, y = sorted((a, b))
                contexts = {self.cut(w[: w.index(x)]) for w in C[h]}
                lower = min(34 + self.mu(S, (x,)) for S in contexts)
                if lower <= h:
                    assert len(contexts) == 1
                    old = self.labels(P, x, h)
                    assert (
                        self.cut(
                            [
                                t
                                for t in switch(P, i)[: switch(P, i).index(x)]
                                if t >= 16
                            ]
                        )
                        not in old
                    )
                    number = len(old)
            else:
                assert len(C[h]) == 1
                x = next(t for t in P[:i][::-1] if t < 16)
                y = next(t for t in P[i + 2 :] if t < 16)
                S = self.cut(t for t in P[: P.index(x)] if t < 16)
                T = S | self.star[x]
                assert 34 + min(self.mu(S, (x,)), self.mu(T, (y,))) > h
                assert 32 + self.mu(T, ()) == fee
            # Paid edges can remove the entire excess, one unit apiece.
            assert self.cross(P, i, q)[0] == fee - q.bit_count()
            assert self.endpoint(switch(P, i)) <= 32
            data.append([a, b, fee, u, v, ids(q), number])
        return {"closure": [[h, len(Y)] for h, Y in C.items()], "prices": data}

    def physical(self):
        # The load at each gap differs from the central one by at least
        # the number of marks crossed. Hence the selected central cut
        # dominates even with all other endpoints and payments held fixed.
        B, M = local(1, 3)
        T = tuple(B[j] for j in past(54, "rightgaps")["orders"][0][1]) + M
        versions = [recipe(orientation(i, j)) for i, j in product((1, 2), (0, 1))] + [
            T,
            T[::-1],
        ]
        proof = []
        for k, w in enumerate(versions):
            marks = local(int(k >= 4), 3)[1]
            status = [0]
            for t in w:
                status.append(status[-1] | (1 << marks.index(t) if t in marks else 0))
            pivot = [2, 3, 4, 5, 0, 7][k]
            height = 16 if k >= 4 else 18
            gap = [
                max(c for c, x in zip(loads(w), status, strict=True) if x == s)
                for s in dict.fromkeys(status)
            ]
            assert all(
                c + (s ^ pivot).bit_count() <= height
                for c, s in zip(gap, dict.fromkeys(status), strict=True)
            )
            assert gap[list(dict.fromkeys(status)).index(pivot)] == height
            proof.append(gap)
        # Reconstruct the original occurrences, modes, nonzero output masks
        # and the full tensor before factoring out disjoint vertices.
        desk = Physical(self.edges, past(54, "rightgaps")["orders"])
        ref = desk.replay(self.original["commands"], {i: 1 for i in range(48)}, 23)
        assert list(map(list, ref["calls"])) == self.original["calls"]
        return [proof, ref["prices"]]


def run(times, inputs):
    begin = perf_counter()
    mark = marked()
    times["erase"] = perf_counter() - begin
    board = Board()
    x = perf_counter()
    result = {
        "marker": mark,
        "exterior": board.exterior(),
        "physical": board.physical(),
        "first": board.opening(),
        "adjacent": board.nearby(),
    }
    times["endpoints"] = perf_counter() - x
    return result
