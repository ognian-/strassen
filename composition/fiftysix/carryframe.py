"""Price folded reassociations and monomial frame calibration on paired cut walks."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, pairwise, product

from ..lvi_pilot import pentagon as pent
from ..lvi_pilot import transport as tr
from ..lvi_pilot.guardlength import WORDS


def columns(word, laps):
    q = tr.I
    out = []
    for _ in range(laps):
        jumps = []
        for a, b in pairwise(tr.path(word)):
            v = tr.edge(a, b)
            q = tr.compose(v, q)
            if v != tr.I:
                out.append(q)
                jumps.append("A" if v == tr.A else "B")
        assert "".join(jumps) == word
    return tuple(out)


@cache
def slot(a, b, weight=1):
    # A comparison needs a nonzero response on every grade.
    # Known images require nonzero response only on the chosen grade.
    # Unknown images require all signed columns to be distinct.
    seen = set()
    ok = 0
    for i, (l, r) in enumerate(zip((0, *a), (0, *b), strict=True)):
        x = tr.scale(1 if l >= 0 else -1, tr.E[abs(l)])
        y = tr.scale(1 if r >= 0 else -1, tr.E[abs(r)])
        v = tr.add(x, tr.scale(weight, y))
        d = tr.add(y, tr.scale(-1, x))
        assert tr.add(v, tr.scale(-weight, d)) == tr.scale(1 + weight, x)
        if i and any(v):
            ok |= 1 << (i - 1)
            seen.add(v)
            seen.add(tr.scale(-1, v))
    return ok == 127, ok, len(seen) == 14


def parity(g, x):
    return (g & x).bit_count() % 2


@cache
def minimal(d, axes=False):
    G = (1, 2, 4) if axes else tuple(range(1, 8))
    # Every inclusion-minimal list has at most 3d entries.
    out = []
    for n in range(3, 3 * d + 1):
        for S in combinations_with_replacement(G, n):
            v = [sum(parity(g, x) for x in S) for g in range(1, 8)]
            if min(v) >= d and all(
                any(y == d and parity(i, g) for i, y in enumerate(v, 1)) for g in S
            ):
                out.append(S)
    return tuple(out)


def matching(S, masks):
    # Maximum number of free calibration slots. Fully universal slots
    # are reserved for later since any instruction can use one.
    dest = {}

    def augment(i, seen):
        for j, h in enumerate(masks):
            if (h >> (S[i] - 1)) & 1 and j not in seen:
                seen.add(j)
                if j not in dest or augment(dest[j], seen):
                    dest[j] = i
                    return True
        return False

    for i in range(len(S)):
        augment(i, set())
    return tuple(sorted(dest.items()))


@cache
def allocation(masks, d, axes):
    return tuple((S, matching(S, masks)) for S in minimal(d, axes))


def plan(states, d, kind, route):
    L = len(route) - 1
    free = [j for j, (ok, *_) in enumerate(states) if ok]
    weak = [j for j, (ok, *_) in enumerate(states) if not ok]
    if kind == "unknown":
        S, M = min(minimal(d), key=len), ()
        want = max(
            0,
            len(S) - sum(inject for ok, mask, inject in states),
            len(S) + L - len(free),
        )
    elif kind == "grade":
        S, M = (), ()
        want = max(0, L - len(free))
    else:
        vals = [
            (max(0, L + len(v) - len(g) - len(free)), len(v), v, g)
            for v, g in allocation(
                tuple(states[j][1] for j in weak), d, kind == "anchors"
            )
            if len(v) + L <= len(states)
        ]
        if not vals:
            return None
        want, _, S, M = min(vals)
    if len(S) + L > len(states):
        return None
    T = [0] * len(states)
    if kind == "unknown":
        # The unknown-frame calibration slots form a subset of the clean ones.
        js = sorted(range(len(T)), key=lambda j: (not states[j][2], states[j][0], j))
        for i, j in enumerate(js[: len(S)]):
            T[j] = S[i]
    else:
        for j, i in M:
            T[weak[j]] = S[i]
        spare = [j for j in free + weak if not T[j]]
        for x, j in zip(sorted((Counter(S) - Counter(T)).elements()), spare):
            T[j] = x
    used = sorted([j for j in free + weak if not T[j]][:L])
    for h, v in zip(used, route[1:], strict=True):
        T[h] = -1 - v
    paid = []
    for j, x in enumerate(T):
        good, mask, inject = states[j]
        if (
            x < 0
            and not good
            or x > 0
            and not (inject if kind == "unknown" else (mask >> (x - 1)) & 1)
        ):
            paid.append(j)
    assert sum(bool(t) for t in T) == L + len(S)
    assert len(paid) == want
    return [len(paid), len(S) + L, paid, T]


def verify(pairs):
    T = pent.table()
    # Directly transport signed monomials through all five trees.
    for a, b in set(pairs):
        assert slot(a, b, 2) == (True, 127, True)
        for g in [a, b]:
            for x in range(8):
                V = (0, *g)
                vals = [V[i] for i in [x, 1, 2, 4]]
                q = pent.signs(T, *map(abs, vals))
                images = [(-1) ** sum(v < 0 for v in vals) * s for s in q]
                v = V[x ^ 7]
                assert images == [
                    (1 if v >= 0 else -1) * s for s in pent.signs(T, x, 1, 2, 4)
                ]


def run(times, inputs):
    T = pent.table()
    words = pent.code(T, 1, 2, 4)
    routes = [
        [
            pent.shortest(words, a, d, c)
            for a, c in [(range(5), False), ((0,), False), ((0,), True)]
        ]
        for d in range(1, 4)
    ]
    frames = pent.monomials(T)
    assert len(frames) == 1344
    minima = []
    for d in range(1, 4):
        S = minimal(d)
        assert [*minimal(d, True)] == [tuple(sorted([1, 2, 4] * d))]
        assert min(map(len, S)) == [3, 4, 6][d - 1]
        minima.append(sorted(Counter(map(len, S)).items()))
    names = ("grade", "known", "anchors", "unknown")
    reps = {}
    rows = []
    for shift, suffix, laps in product(range(8), ("", "AB", "BA"), (1, 2)):
        U, V = [v[shift:] + v[:shift] + suffix for v in WORDS]
        pairs = tuple(zip(columns(U, laps), columns(V, laps), strict=True))
        verify(pairs)
        states = tuple(slot(a, b) for a, b in pairs)
        key = states
        if key not in reps:
            reps[key] = [
                [[plan(states, d, k, r) for k in names] for r in routes[d - 1]]
                for d in range(1, 4)
            ]
        rows.append([shift, suffix, laps, list(reps).index(key)])
    return {
        "routes": routes,
        "minimal": minima,
        "observers": names,
        "rows": rows,
        "cases": list(reps.items()),
    }
