"""Sharp serial routes for the LIV cubic presentation, including paid registers."""

from collections import Counter
from functools import cache
from itertools import pairwise, product
from time import perf_counter

from ..fiftyfour import thirdport
from ..fiftyfour._cubics import Table, adj, recipe
from ..fiftyfour._serialports import Physical, orientation, single, tariffs
from ..fiftyfour._vertex import local
from ..fiftyfour.common import past
from ..fiftyfour.cubics import instance
from ..fiftythree.barriers import loads


def oneedge(edges, desk):
    graph = Table(*adj(edges))
    lower = []
    winners = []
    for i, e in enumerate(edges):
        for c in (0, 1):
            bound, full, counts = tariffs(graph, {e: c}).optimum()
            h = full[0]
            lower.append([i, c, bound[0], h, counts[-1][-1]])
            if h == 25:  # no option exercised
                continue
            commands = single(graph, *e, c, h)
            wd = [(op, i if op == "split" else v, t) for op, v, t in commands]
            out = desk.replay(wd, {i: c}, h)
            winners.append([i, c, out["prices"], wd])
    return {"lower": lower, "strict": winners}


def positions(source, target):
    assert Counter(source) == Counter(target)
    Q = {x: iter([j for j, y in enumerate(source) if y == x]) for x in set(source)}
    return [next(Q[t]) for t in target]


def route(U, P, Q, heads=0):
    """Peel off heads then tails of Q, a single labelled relocation per turn."""
    word = list(P)
    assert sorted(word) == sorted(Q) == list(range(len(U)))
    h = max(loads([U[i] for i in word]))
    count = 0
    for j in [*range(heads), *reversed(range(heads, len(U)))]:
        k = word.index(Q[j])
        if j != k:
            count += 1
            word.insert(j, word.pop(k))
            h = max(h, max(loads([U[i] for i in word])))
    assert word == list(Q)
    return [count, h]


def core(U, Q, idx, h):
    """Connected component after dropping all but idx, with the original charges."""
    start = tuple(sorted(idx))
    dest = tuple(i for i in Q if i in idx)
    assert max(loads([U[i] for i in start])) <= h
    todo = [start]
    seen = set(todo)
    for p in todo:
        for i in range(len(p) - 1):
            q = p[:i] + (p[i + 1], p[i]) + p[i + 2 :]
            if q not in seen and max(loads([U[j] for j in q])) <= h:
                seen.add(q)
                todo.append(q)
    return [len(todo), dest in seen]


def under(U, h):
    """Exact width test. Drain all occurrences wholly contained in the used union."""

    @cache
    def visit(x):
        remaining = [t for t in U if t & ~x]
        if not remaining:
            return ()
        one = two = 0
        for t in remaining:
            two |= one & t
            one |= t
        for t in dict.fromkeys(remaining):
            y = x | t
            if (y & ((one & ~t) | two)).bit_count() <= h:
                tail = visit(y)
                if tail is not None:
                    return (U.index(t),) + tail
        return None

    order = visit(0)
    n = visit.cache_info().currsize
    visit.cache_clear()
    return [n, order]


def left_walk(L):
    U = L[0]
    P = list(range(90))
    Q = positions(U, L[2])
    idx = [5, 6, 9, 14, 56, 73, 74, 85]
    lower = core(U, Q, idx, 20)
    assert not lower[1] and all(U.count(U[j]) == 1 for j in idx)
    # Pure low and high columns. Reorder the last high-column group at width nine.
    A = [i for i, t in enumerate(U) if not t & ~0x333333333]
    B = [75, 76, 77, 87, 88, 82, 83, 84, 85, 86, 78, 79, 80, 81]
    G = [i for i, t in enumerate(U) if not t & ~0xCCCCCCCCC and i not in B]
    X = G + [14] + A + [74] + B + [89]
    Y = G + [14] + A + B + [74, 89]
    Z = G + [14] + B + A + [74, 89]
    T = G + B + [89, 14, 74] + A
    mirrored = [Q[i] for i in T]
    assert all(
        U[Q[i]] == (t & 4095) | ((t >> 12 & 4095) << 24) | ((t >> 24) << 12)
        for i, t in enumerate(U)
    )
    fees = [
        route(U, P, X),
        route(U, X, Y),
        route(U, Y, Z),
        route(U, Z, T, 43),
        route(U, T, mirrored),
    ]
    for i in (0, 2):
        fees.append(route(L[i], P, positions(L[i], L[i + 1])))
    assert max(h for _, h in fees) == 21 and max(h for _, h in fees[-2:]) == 18
    return {
        "projection": idx,
        "component": lower,
        "pivots": [X, Y, Z, T],
        "routes": fees,
    }


def right_walk(R):
    tags = [(x, i >= 81) for i, x in enumerate(R)]
    P = list(range(len(R)))
    Q = positions(tags, tags[::-1])
    I = [i for i, x in enumerate(R) if not x & ~0x333333333]
    J = [i for i, x in enumerate(R) if not x & ~0xCCCCCCCCC]
    D = sorted(set(P) - set(I + J))
    assert D == [35, 37, 48] and max(I) < min(j for j in J if j >= 49)
    # Four entries of the second part start before the last first-part entry.
    # Their early appearances must remain in the low component.
    lower = []
    for group, h in [(I, 12), (J, 9)]:
        U = [R[j] for j in group]
        a, b = [under(U, w) for w in (h - 1, h)]
        assert a[1] is None and b[1] is not None
        lower.append([h, a[0], b])
    # Compute the two order readings by moving outliers outwards.
    base = I + D + J
    readings = [
        route(R, P, base),
        route(R, Q, [i for part in [J, D, I] for i in Q if i in part]),
    ]
    assert max(h for _, h in readings) < 21
    A = [
        35,
        *[i for i in I if i <= 9],
        *[i for i in I if 13 <= i < 30],
        37,
        31,
        10,
        11,
        12,
        30,
        32,
        33,
        34,
        *range(41, 48),
        48,
    ]
    B = [
        36,
        38,
        39,
        40,
        *range(51, 61),
        81,
        82,
        *range(66, 76),
        50,
        77,
        78,
        80,
        79,
        63,
        64,
        65,
        76,
        83,
        62,
        49,
        61,
    ]
    assert sorted(A) == sorted(I + D) and sorted(B) == J
    # Moving each member of B in front of A visits the entire cut grid.
    fees = [route(R, P, A + B), route(R, A + B, B + A, len(B)), route(R, Q, B + A, 68)]
    assert max(t[1] for t in fees) == 21
    return {
        "disjoint": [I, J],
        "removed": D,
        "widths": lower,
        "readings": readings,
        "cross": [A, B],
        "routes": fees,
    }


def crossing(desk, entry, paid):
    """First two blocks of one physical attaining order and the full inverted order."""
    commands = entry["replay"]["commands"]
    flipped = commands[1::-1] + commands[2:]
    mode = {j: int(j not in paid) for j in range(len(desk.E))}
    # Reprice both endpoints, allowing the purchase set to be altered.
    orig = entry["replay"]
    p = orig["blocks"][1]
    q = orig["blocks"][2]
    inv = orig["calls"][p:q] + orig["calls"][:p] + orig["calls"][q:]

    def cap(calls):
        active = set()
        fees = [0]
        seq = []
        for i, k in calls:
            seq.append(desk.T[i][-1] if k == 2 else desk.split[i][k])
            if i in unpaid:
                active.symmetric_difference_update([i])
            fees.append(len(active))
        return max(u + v for u, v in zip(loads(seq), fees, strict=True))

    unpaid = {desk.mark[i] for i in mode if mode[i]}
    a = desk.replay(commands, mode, cap(orig["calls"]))
    b = desk.replay(flipped, mode, cap(inv))
    assert b["calls"] == list(map(tuple, inv))

    def cuts(calls):
        L = [0]
        s = 0
        for i, k in calls:
            if i in unpaid:
                s ^= 1 << i
            L.append(s)
        return list(
            zip(
                loads(
                    [desk.T[i][-1] if k == 2 else desk.split[i][k] for i, k in calls]
                ),
                L,
                strict=True,
            )
        )

    F = cuts(orig["calls"][:p])
    G = cuts(orig["calls"][p:q])
    peak, x, y = max(
        (v + w + (s ^ t).bit_count(), x, y)
        for x, (v, s) in enumerate(F)
        for y, (w, t) in enumerate(G)
    )
    return [sorted(paid), a["prices"], b["prices"], [peak, x, y]]


def tolls(desk):
    data = past(54, "gapprices")["graphs"][1]
    assert data["edges"] == [list(e) for e in desk.E]
    first = data["routes"][0]
    last = data["routes"][-1]
    assert last["paid"] == [] and [t[1] for t in last["replay"]["commands"][:2]] == [
        15,
        12,
    ]
    paths = [[15, 13, 5, 7, 3, 1, 9, 11, 15], [12, 14, 14, 12, 12]]
    links = []
    seen = set()
    for path in paths:
        nodes = [(i % 2, t) for i, t in enumerate(path)]
        assert len(set(nodes)) == len(nodes) - 1 and not seen & set(nodes)
        seen.update(nodes)
        W = [
            desk.E.index((x, y) if i % 2 == 0 else (y, x))
            for i, (x, y) in enumerate(pairwise(path))
        ]
        assert [W[0], W[-1]] == desk.G[0, path[0]][1:]
        assert 0 not in W
        links.append(W)
    group = [crossing(desk, last, P) for P in [[], [46], [46, 37], [0]]]
    assert [g[-1][0] for g in group] == [38, 37, 36, 38]
    return {
        "cycles": links,
        "pair": group,
        "first": crossing(desk, first, first["paid"]),
    }


def run(times, inputs):
    z = perf_counter()
    T = thirdport.run({}, inputs)
    assert len(T["screens"]) == 34
    orders = past(54, "rightgaps")["orders"]
    torus = past(54, "cubics")["torus"]
    replay = []
    for V in torus:
        edges = list(map(tuple, V["edges"]))
        case = instance(edges, orders)
        assert case["schedule"]["order"] == V["schedule"]["order"]
        replay.append([len(edges), case["bound"][0], case["exact"][0]])
    times["controls"] = perf_counter() - z
    desk = Physical(edges, orders)
    z = perf_counter()
    one = oneedge(edges, desk)
    times["oneedge"] = perf_counter() - z
    L = [recipe(orientation(a, b)) for a, b in product([1, 2], range(2))]
    B, M = local(1, 3)
    R = tuple(B[j] for j in orders[0][1]) + M
    return {
        "third": [len(T["samples"]), Counter(str(t[2]) for t in T["orders"])],
        "joint": replay,
        "oneedge": one,
        "left": left_walk(L),
        "right": right_walk(R),
        "tolls": tolls(desk),
    }
