"""One polynomial with the same four legal edits and hidden ring context."""

from itertools import product

from ..fiftynine.ringshift import solve, strip
from ..fiftyseven.choicesbase import past
from .observations_controller import EXTRA, SITES, price, residual


def truth(points, added):
    return sum(
        (
            solve(
                (*added, *(p for i, V in enumerate(points) if j >> i & 1 for p in V)), 4
            )
            < 0
        )
        << j
        for j in range(16)
    )


def classes():
    rows = {}
    for c in product(range(5), repeat=4):
        T = strip(c)
        points = tuple((T[i],) for i in SITES)
        if truth(points, ()) != 32768:
            continue
        for g in product(*EXTRA):
            extra = tuple(T[i] for i in g if i is not None)
            if solve(extra, 4) < 0:
                continue
            t = truth(points, extra)
            rows.setdefault(t, []).append((c, g, points, extra))
    return rows


def merged(modes):
    P = [
        tuple(sorted({t for c, g, nodes, extras in modes for t in nodes[j]}))
        for j in range(4)
    ]
    X = tuple(sorted({t for c, g, nodes, extras in modes for t in extras}))
    return truth(P, X)


def correction(table, raw):
    change = [(table >> i & 1) ^ z for i, z in enumerate(raw)]
    for j in range(4):
        for i in range(16):
            if i >> j & 1:
                change[i] ^= change[i ^ (1 << j)]
    terms = [i for i, c in enumerate(change) if c]
    assert all(
        v ^ sum((i & m) == m for m in terms) % 2 == table >> i & 1
        for i, v in enumerate(raw)
    )
    return terms


def advice(t, items):
    """Cover by fully tested joint groups, with equal-size lower cliques."""
    from itertools import combinations

    rows = list({(P, X): (c, g, P, X) for c, g, P, X in items}.values())
    G = [0] * len(rows)
    for i, j in combinations(range(len(rows)), 2):
        if merged([rows[i], rows[j]]) != t:
            G[i] |= 1 << j
            G[j] |= 1 << i
    parts = []
    for i in sorted(range(len(rows)), key=lambda i: G[i].bit_count(), reverse=True):
        for g in parts:
            if merged([rows[j] for j in (*g, i)]) == t:
                g.append(i)
                break
        else:
            parts.append([i])
    E = (1 << len(rows)) - 1
    W = []
    while E:
        i = max(
            (j for j in range(len(G)) if E >> j & 1),
            key=lambda j: (G[j] & E).bit_count(),
        )
        W.append(i)
        E &= G[i]
    assert len(parts) == len(W)
    return {
        "modes": [[*c, *g] for c, g, _, _ in rows],
        "cover": parts,
        "clique": W,
    }


def run():
    data = classes()
    R = []
    hidden = 0
    for t, J in sorted(data.items()):
        h = merged(J)
        Q = advice(t, J)
        by_mark = {}
        for y in J:
            by_mark.setdefault(y[1], []).append(y)
        extra = sum(len(V) for V in by_mark.values() if merged(V) != t)
        hidden += extra
        R.append([t, len(J), len(Q["modes"]), h, extra, Q])
    old = past(60, "observations_controller")
    assert [r[:2] for r in R] == [r[:2] for r in old["types"]]
    raw = next(
        v
        for v in past(56, "returnface")["path"]
        if v["k"] == 4 and not v["normalized"] and not v["extra"]
    )["raw"]["values"]
    T = {}
    for c in product(range(5), repeat=2):
        W = strip(c)
        points = tuple((W[i],) for i in SITES)
        T.setdefault(truth(points, ()), []).append((c, (), points, ()))
    plain = []
    for t, J in sorted(T.items()):
        h = merged(J)
        Q = advice(t, J)
        plain.append(
            [
                t,
                len(J),
                h,
                price(h, 7),
                price(h, 8),
                len({residual(h, j) for j in range(8)}),
                correction(h, raw),
                Q,
            ]
        )
    return {
        "acts": old["acts"],
        "plain": plain,
        "marked": R,
        "failure_after_marks": hidden,
    }
