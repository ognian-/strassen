"""One common readiness table at the fourth report and exact extension prices."""

from collections import Counter, defaultdict
from itertools import combinations as choose
from time import perf_counter

import numpy as np
from scipy.optimize import linear_sum_assignment

from ..fiftyfour._lights import Lights
from ..fiftyfour.common import past
from ..fiftyfour.latched import fix
from ..fiftyfour.rawlamps import live, scan
from ..fiftyfour.sixtyfour import reduce_word

EXTRA = [
    "a",
    "ab",
    "ad",
    "ae",
    "ah",
    "ak",
    "ei",
    "el",
    "abd",
    "abe",
    "abh",
    "abk",
    "ade",
    "adh",
    "adk",
    "aeh",
    "aei",
    "aek",
    "ael",
    "ahk",
    "ahm",
    "bei",
    "bel",
    "dei",
    "del",
    "ehi",
    "ehl",
    "eik",
    "ekl",
]
VALUES = [
    64,
    97,
    98,
    68,
    72,
    80,
    38,
    37,
    99,
    101,
    73,
    81,
    70,
    74,
    82,
    76,
    100,
    84,
    69,
    88,
    104,
    39,
    53,
    54,
    55,
    110,
    47,
    52,
    61,
]


def extend():
    g = Lights()
    g.H.append([(s, (*w, j), y) for s, w, x in g.H[-1] for j, y in g.next[x].items()])
    g.dates.append(sorted({x for _, _, x in g.H[4]}))
    g.classes.append(Counter(g.word(x) for x in g.dates[-1]))
    assert len({g.ready[x] for x in g.dates[-1]}) == 166
    return g


def name(g, x):
    return reduce_word(g.word(x))


def direct(g):
    pairs = []
    for d, H in enumerate(g.H):
        B = [{w: x for t, w, x in H if t == s} for s in (0, 1)]
        W = B[0].keys() & B[1].keys()
        P = {(B[0][w], B[1][w]) for w in W}
        assert len({x for p in P for x in p}) == len(P) * 2
        if d < 4:
            for a, b in P:
                assert len(g.next[a].keys() & g.next[b].keys()) >= 2
        pairs.append(
            [
                len(H),
                len(g.dates[d]),
                len(W),
                len(P),
                len({name(g, x) for x in g.dates[d]}),
            ]
        )
    return pairs


def fresh(g):
    P = {name(g, x) for A in g.dates[:4] for x in A}
    M = dict(zip("bdehkm", [1, 2, 4, 8, 16, 32], strict=True))
    D = {s: sum(M[i] for i in s) for s in sorted(P) if set(s) <= M.keys()}
    D.update(hmn=32, bj=65, dg=66)
    D.update(zip(EXTRA, VALUES, strict=True))
    assert set(D) == P and len(set(D.values())) == len(D) == 63
    return D


def dual(cost, slots):
    # Difference constraints on column potentials. Start every column at zero.
    V = np.zeros(cost.shape[1], dtype=np.int64)
    for _ in range(len(V) + 1):
        U = cost[np.arange(len(slots)), slots] - V[slots]
        W = np.minimum(V, (cost - U[:, None]).min(0))
        if np.array_equal(V, W):
            break
        V = W
    assert np.all(U[:, None] + V[None, :] <= cost)
    assert (V <= 0).all() and U.sum() + V.sum() == cost[
        np.arange(len(slots)), slots
    ].sum()
    return U.tolist(), V.tolist()


class Extension:
    """One code per reduced name. New names first occur on the last report."""

    def __init__(self, g):
        allnames = {name(g, x) for B in g.dates for x in B}
        old = {name(g, x) for B in g.dates[:-1] for x in B}
        self.old = sorted(old)
        self.new = sorted(allnames - old)
        assert len(self.old) == len(self.new) == 63
        M = {s: i for i, s in enumerate(self.old + self.new)}
        self.rows = []
        self.dist = np.array(
            [[(i ^ j).bit_count() for j in range(128)] for i in range(128)],
            dtype=np.int32,
        )
        for H, B in zip(g.H[1:], g.dates[1:], strict=True):
            counts = Counter(name(g, x) for x in B)
            C = Counter()
            for s, w, x in H:
                a = g.seed[s]
                T = [M[""]]
                for i in w:
                    a = g.next[a][i]
                    T.append(M[name(g, a)])
                assert a == x
                C[tuple(T), 8 * (counts[name(g, x)] - 1)] += 1
            X, Y, Z = zip(*((p, q, z) for (p, q), z in sorted(C.items())), strict=True)
            self.rows.append((np.array(X), np.array(Y), np.array(Z)))

    def solve(self, D, peak, proof=False):
        T = np.array([D[s] for s in self.old])
        V = np.array(sorted(set(range(128)) - set(D.values())))
        big = 1000000
        A = np.zeros((63, 65), dtype=np.int64)
        total = 0
        for H, Q, N in self.rows:
            st = H[:, :-1]
            F = self.dist[T[st[:, :-1]], T[st[:, 1:]]].sum(1)
            total += int(F @ N)
            i = H[:, -1] < 63
            U = T[st[:, -1]]
            z = self.dist[U[i], T[H[i, -1]]]
            if ((z + F[i] + Q[i]) > peak - 7).any():
                return None
            total += int(z @ N[i])
            if not i.all():
                assert H.shape[1] == 5
                d = self.dist[U[~i, None], V]
                C = d * N[~i, None]
                C[d + F[~i, None] + Q[~i, None] > peak - 7] = big
                np.add.at(A, H[~i, -1] - 63, C)
        x, y = linear_sum_assignment(A)
        if (A[x, y] >= big).any():
            if proof:
                return {
                    "empty": [
                        self.new[i] for i, row in enumerate(A) if row.min() >= big
                    ]
                }
            return None
        value = total + int(A[x, y].sum())
        if not proof:
            return value
        U, W = dual(A, y)
        return {
            "total": value,
            "constant": total,
            "dual": [U, W],
            "codes": D | {s: int(V[t]) for s, t in zip(self.new, y, strict=True)},
        }


def certify(g, Z, peak):
    D = Z["codes"]
    sink = min(set(range(128)) - set(D.values()))

    def key(x):
        s = name(g, x)
        return s if s in D else s.replace("k", "")

    C = {x: D.get(key(x), sink) for x in g.nodes}
    T = {}
    for x, i, y in g.edges:
        assert T.setdefault((C[x], i), C[y]) == C[y]
    Q = g.buy([0, 0], 7, lambda c, j: T[c, j], 4)
    assert Q["price"] == peak and Q["graph"] == [4129, 17679, [(1, 4129)]]
    assert sum(r[5][0] for r in Q["dates"]) == Z["total"]
    return Z | {
        "sink": sink,
        "date_rows": Q["dates"],
        "graph": Q["graph"],
        "steps": len(T),
    }


def old_bound(g, D):
    # Every old labelled transition remains mandatory until date three.
    T = {}
    for H in g.H[1:4]:
        for s, w, x in H:
            j = w[-1]
            o = D[name(g, x | (1 << j))]
            v = D[name(g, x)]
            assert T.setdefault((o, j), v) == v
    forced = {}
    for s, w, x in g.H[4]:
        j = w[-1]
        a = D[name(g, x | (1 << j))]
        if (a, j) in T:
            forced.setdefault(T[a, j], (s, w, x))
    assert len(forced) == 54
    cones = []
    for j in "bdeh":
        prefix = "bdeh".replace(j, "")
        v = D[prefix]
        assert v.bit_count() == 3
        S = set([v] + [v ^ (1 << i) for i in range(7)])
        cones.append((prefix, sorted(S - forced.keys())))
    assert all(len(s) == 1 for _, s in cones) and len({s[0] for _, s in cones}) == 4
    return {"cones": cones, "fixed": sorted(forced.items())}


def raw(g):
    delta = 0
    for B in g.dates:
        for x in B:
            delta |= g.ready[x] ^ g.ready[g.seed[0]]
    axes = sorted(j for j in g.ops if delta >> j & 1)
    assert axes == [*g.axes, 64]
    g.axes = axes
    forced = []
    for j in axes:
        D = {}
        for (c, i), S in g.update(set(g.ops) - {j}).items():
            for a, b in choose(S, 2):
                for h in axes:
                    if (a ^ b) >> h & 1:
                        D.setdefault(h, [j, h, c, i, S[a], S[b]])
        forced.extend(D.values())
    needs = [(i, j) for i, j, *_ in forced]
    for j in axes:
        K = [j] + [i for i, h in needs if h == j]
        assert all(len({v >> j & 1 for v in S}) == 1 for S in g.update(K).values())
    R = scan(g, 4, needs, live(g))
    g.axes = g.axes[:-1]
    return {
        "axes": axes,
        "forced": forced,
        "size": R["size"],
        "best": [[v, U, n, t["dates"]] for v, U, n, t in R["best"]],
    }


def replay_control(g, width, table):
    # Keep every route at and after mergers, including policies exceeding
    # one stored route bit so we can detect a model violation.
    stats = []
    for H in g.H[1:]:
        D = defaultdict(dict)
        Z = []
        for s, w, x in H:
            f = c = 0
            for j in w:
                v = table(c, j)
                f += (c ^ v).bit_count()
                c = v
            D[c][x] = max(D[c].get(x, 0), f)
            Z.append((c, x, f))
        Q = {}
        for c, B in D.items():
            h = max(B.values())
            while (
                t := g.solvepaid(tuple(sorted((x, (h - f) // 8) for x, f in B.items())))
            ) is None:
                h += 1
            Q[c] = t
        R = [(f, len(g.trace(x, Q[c])[0])) for c, x, f in Z]
        stats.append(
            [
                len(D),
                max(map(len, D.values())),
                sum(f for f, q in R),
                sum(q for f, q in R),
                max(f + q * 8 + width for f, q in R),
            ]
        )
    seen = defaultdict(set)
    for x in g.seed:
        seen[x].add(0)
    steps = 0
    for x in sorted(g.nodes, key=int.bit_count, reverse=True):
        assert seen[x]
        for j, y in g.next[x].items():
            for c in seen[x]:
                a = table(c, j)
                assert a < 1 << width
                seen[y].add(a)
                steps += 1
    return [stats, steps, sorted(Counter(map(len, seen.values())).items())]


def reprice(E, D):
    # Every single relocation or transposition of occupied prefix codes.
    # Reoptimize all 63 fourth-date codes after each perturbation.
    M = Counter()
    for i, s in enumerate(E.old[1:], 1):
        for v in sorted(set(range(128)) - set(D.values())):
            M[E.solve(D | {s: v}, 19) or 0] += 1
        for t in E.old[i + 1 :]:
            M[E.solve(D | {s: D[t], t: D[s]}, 19) or 0] += 1
    assert min(v for v in M if v) > 0 and min(v for v in M if v) >= E.solve(D, 19)
    return sorted(M.items())


def run(times, inputs):
    t0 = perf_counter()
    g = extend()
    shared = direct(g)
    E = Extension(g)
    D = fresh(g)
    old = past(54, "sixtyfour")["codes"]
    bound = old_bound(g, old)
    bound["nineteen"] = E.solve(old, 19, True)
    bound["twenty"] = certify(g, E.solve(old, 20, True), 20)
    new = certify(g, E.solve(D, 19, True), 19)
    times["fourth"] = perf_counter() - t0
    t0 = perf_counter()
    new["perturbations"] = reprice(E, D)
    times["neighbors"] = perf_counter() - t0
    t0 = perf_counter()
    W, delta, *_ = fix(g)
    step = g.xortable(W)

    def mixed(c, j):
        return step(c, j) ^ delta.get((c, j), 0)

    xor = past(54, "latched")["linear"][-1][0]
    controls = [replay_control(g, 7, g.xortable(xor)), replay_control(g, 6, mixed)]
    times["controls"] = perf_counter() - t0
    t0 = perf_counter()
    lamps = raw(g)
    times["raw"] = perf_counter() - t0
    return {
        "classes": shared,
        "lexical": E.new,
        "fixed": bound,
        "new": new,
        "controls": controls,
        "raw": lamps,
    }
