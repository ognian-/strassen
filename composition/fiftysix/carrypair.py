"""Path transformations preserving the peak while protecting public service."""

import itertools

from ..fiftyfour._borrow import Routes
from ..fiftythree.owners import sources
from ..fortyseven.common import past
from ._carried import replay
from .gateproof import bits, names

PERMITS = (72, 74, 76, 78)


def qualify(B, g):
    H = B.H
    sets = set(H.values())
    P = B.P
    basics = [H[p] for p in P]
    A = bits(73, 119, 189)
    O = bits(149, 164) | (bits(73) if not g else 0)
    assert basics[71] == A and basics[12] == O
    assert {m for m in sets if m & bits(73)} == {A, bits(73)} | (
        {O} if not g else set()
    )
    assert {m for m in sets if m & bits(119, 189)} == {
        A,
        bits(119),
        bits(189),
        bits(40, 119, 177),
        bits(43, 124, 189),
    }
    assert not bits(40, 43) & B.initial
    assert B.own[11] == bits(70, 124, 177)
    assert {m for m in sets if (m & B.own[11]).bit_count() >= 2} == {B.own[11]}
    assert (
        A not in B.unused
        and O not in B.unused
        and B.own[71] & bits(119, 189) == bits(119, 189)
    )
    if g:
        assert B.own[71] == A
        assert all(m == A or (m & A).bit_count() <= 1 for m in sets)
    else:
        assert B.own[12] == bits(149, 164)
        assert not any(m != O and (m & B.own[12]).bit_count() == 2 for m in sets)
        assert all(not m & bits(119, 189) for m in sets if m & B.own[12])
        for h in range(12):
            q = B.own[h]
            assert q and {p for p, v in H.items() if not q & ~v} == {P[h]}
            assert not any(m & q for m in sets if m & bits(73, 149, 164))
    spares = []
    for h in PERMITS:
        b = basics[h]
        assert b.bit_count() == 2 and not any(b & m for m in basics[:h])
        who = max(names(b))
        stock = B.unused[1 << who]
        assert len(stock) >= 3
        spares.append([h, names(b), len(stock)])
    assert all(sum(bool(m & basics[h]) for h in PERMITS) <= 1 for m in sets)
    return spares


def protect(B, path):
    # Alternate plan. Use after deleting consecutive writes to the
    # same date. A token can then touch at most two other settings.
    slots = {h for h, _ in path}
    assert len(slots) == 2 and 71 not in slots
    assert all(x[0] != y[0] for x, y in itertools.pairwise(path))
    H = B.H
    final = {h: i for i, (h, _) in enumerate(path)}
    answer = []
    for i, (h, v) in enumerate(path):
        old = answer[-1][1] if i else B.P[next(iter(slots - {h}))]
        other = [old]
        if i + 1 < len(path):
            other.append(path[i + 1][1])
        if (
            i != final[h]
            and h < 71
            and (H[v] == bits(73) or max(slots) < 71 and H[v] & bits(119, 189))
        ):
            forbidden = {x[1] for x in answer[-2:] + path[i + 1 : i + 3]}
            r = next(
                t
                for t in PERMITS
                if t not in slots and not any(H[B.P[t]] & H[u] for u in other)
            )
            w = max(names(H[B.P[r]]))
            v = next(s for s in B.unused[bits(w)] if s not in forbidden)
        answer.append([h, v])
    p, A = replay(B, path, False)
    q, E = replay(B, answer, True)
    assert q <= p and all(u[2] <= v[2] for u, v in zip(E, A, strict=True))
    return A, E


def study(B, g):
    saved = qualify(B, g)
    prices = past(55, "longdates")[g]["fees"]
    rows = past(55, "peakdates")[g]["price"]
    kept = sum(m for (_, d, _, _), m in prices if d <= 3)
    closed = sum(m for (_, d, p, c), m in prices if d <= 3 and p == c)
    first = sum(m for (_, d, p, c, w), m in rows if d == 2 and p == w < c)
    samples = []
    if g:

        def new(h, *X):
            return [h, B.unused[bits(*X)][0]]

        for x, y in [(60, 65), (65, 60)]:
            samples.append(protect(B, [new(x, 73), [y, B.P[x]], [x, B.P[y]]]))
            for a, b in [(119, 189), (189, 119)]:
                samples.append(protect(B, [new(x, a), new(y, b), new(x, 157)]))
    return {
        "shortest": kept,
        "floor": closed,
        "extra": first,
        "donors": saved,
        "traces": samples,
    }


def run(times, inputs):
    P, L = sources()
    return [study(Routes(P, F), g) for g, F in enumerate(L)]
