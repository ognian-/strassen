"""Positive classes and both cancellation tests on every live interval."""

from collections import Counter, defaultdict
from functools import cache
from itertools import pairwise, permutations

from ..fiftyfive import gatesquare, squares, toward


def state(w):
    return "".join(sorted(w))


def classify(W, allow):
    sub = defaultdict(set)
    for w in W:
        for i in range(len(w) + 1):
            u = state(w[:i])
            for j in range(i, len(w) + 1):
                sub[u, state(w[:j])].add(w[i:j])
    classes = {}
    failures = []
    tests = 0
    for (u, v), paths in sorted(
        sub.items(), key=lambda x: (len(x[0][1]) - len(x[0][0]), x[0])
    ):
        seen = {}
        for w in sorted(paths):
            if w in seen:
                continue
            seen[w] = w
            q = [w]
            for t in q:
                for i, (a, b) in enumerate(pairwise(t)):
                    if a == b:
                        continue
                    nxt = t[:i] + b + a + t[i + 2 :]
                    if (
                        nxt in paths
                        and nxt not in seen
                        and allow(state(u + t[:i]), state(a + b))
                    ):
                        seen[nxt] = w
                        q.append(nxt)
        classes[u, v] = seen
        if u == v:
            continue
        for direction in (0, -1):
            keyed = {}
            for w, x in sorted(seen.items()):
                a = w[direction]
                y = (
                    classes[state(u + a), v][w[1:]]
                    if direction == 0
                    else classes[u, v.replace(a, "", 1)][w[:-1]]
                )
                k = (a, x)
                tests += 1
                val = keyed.setdefault(k, (y, w))
                if val[0] != y:
                    failures.append(
                        [u, v, "left" if direction == 0 else "right", val[1], w]
                    )
    t = state(next(iter(W)))
    C = classes["", t]
    return {
        "paths": len(W),
        "components": sorted(Counter(C.values()).values()),
        "intervals": len(classes),
        "tested": tests,
        "collisions": len(failures),
        "first": failures[:2],
    }, C


@cache
def orders(split):
    pool = "ACXYWZ" + ("x" if split else "")
    out = []
    for p in permutations(pool):
        if p[0] not in "AC" or p[-1] not in "WZ":
            continue
        k = max(p.index(t) for t in "AC")
        j = min(p.index(t) for t in "WZ")
        a = p.index("X")
        b = p.index("x") if split else a
        if b < a:
            continue
        y = p.index("Y")
        if min(b, y) >= k or j >= max(a, y):
            continue
        out.append("".join(p))
    return out


def board(split, missing):
    def allowed(u, p):
        return split or p != "XY" or u not in missing

    def legal(w):
        return not (
            split and state(w[: w.index("Y")]) in {state(x + "X") for x in missing}
        )

    W = set(filter(legal, orders(split)))
    # Check that the actual retained state and available next letter suffice.
    edges = defaultdict(set)
    for w in W:
        for k, a in enumerate(w):
            edges[state(w[:k])].add(a)
    q = [""]
    for v in q:
        q.extend(v + a for a in sorted(edges[state(v)]))
    assert {v for v in q if len(v) == len(next(iter(W)))} == W
    info, C = classify(W, allowed)
    table = []
    for start, other in ("AC", "CA"):
        for end, last in ("WZ", "ZW"):
            X = "Xx" if split else "X"
            left = start + X + other + end + "Y" + last
            right = start + "Y" + other + end + X + last
            table.append([left, right, C[left] == C[right]])
    # Each edge that is present equates one start label to one end label.
    # A closed chain equates the labels at its two ends in every group.
    colors = {x: x for x in "ACWZ"}
    for x in "AC":
        for y in "WZ":
            if x + y not in missing:
                old = colors[y]
                colors = {k: (colors[x] if z == old else z) for k, z in colors.items()}
    codes = defaultdict(set)
    for w in W:
        start = w[0]
        end = next(x for x in "WZ" if x != w[-1])
        delta = (ord(colors[start]) - ord(colors[end])) * int(
            w.index("X") < w.index("Y")
        )
        codes[C[w]].add((start, end, delta))
    assert all(len(val) == 1 for val in codes.values())
    info["group_classes"] = len(set.union(*codes.values()))
    assert info["collisions"] == 0 and len(codes) == 4 + len(missing)
    assert info["group_classes"] == len(codes) - int(len(missing) == 1)
    info["corners"] = table
    return info


def marks(u, p):
    pt = tuple(u.count(x) for x in "XYZ")
    k = next(i for i, x in enumerate("XYZ") if x not in p)
    return not set(toward.rhombus(pt, k)).intersection(toward.MARKS)


def run(times, inputs):
    result = {}
    for split in (False, True):
        data = []
        for mask in range(16):
            ban = [u for i, u in enumerate(("CW", "CZ", "AW", "AZ")) if mask >> i & 1]
            data.append(board(split, ban))
        result["deleted" if split else "barred"] = data
    full = squares.edges((2, 2, 2))
    match, _, moves, _ = gatesquare.solve(6)
    b = gatesquare.board(moves, 122, gatesquare.CHAINS)
    veto = gatesquare.blocked(gatesquare.observations(b, match, gatesquare.CHAINS))
    for k, bans in (("Y", {"100Y", "211Y"}), ("chords", veto)):
        W = squares.legal(full, bans)
        info, C = classify(W, lambda u, p: True)
        assert info["collisions"]
        if k == "Y":
            a, z = "XXYYZZ", "XXYZZY"
            assert C[a] != C[z]
            trail = squares.route(W, "YXXYZZ", "YXXZZY")
            assert len(trail) == 9
            info["positive"] = trail
        result[k] = info
    info, C = classify(toward.board(3)[0], marks)
    proof = toward.certificate()
    assert len(set(C.values())) == proof["free_group_classes"] == 22
    result["lift"] = info
    return result
