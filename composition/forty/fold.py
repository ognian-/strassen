"""Synchronize both orders with arbitrary suffix length."""

from ..shared_fold import BITS, image, intersections, ORDERS
from .common import get, past


def simulate(H, initial, depth, cells=None):
    if cells is None:
        cells = past(24, "dispatch")["cells"]
    G = [set() for _ in H]
    for order, init in zip(ORDERS, initial):
        cur = set(zip(init, range(512)))
        for e in order:
            for i, v in cur:
                G[i].add(v)
            cur = {(H[i][BITS.index(e)], v | e) for i, v in cur}
        seen = set()
        d = 0
        while cur:
            for i, v in cur:
                G[i].add(v)
            seen |= cur
            if depth == d:
                break
            cur = {(H[i][j], v | e) for i, v in cur for j, e in enumerate(BITS)} - seen
            d += 1
    bad = [[i, sorted(g)] for i, g in enumerate(G) if not all(intersections(g, cells))]
    return bad, list(map(sorted, G))


def run(times, inputs):
    z = get("fold")
    U, V = z["oriented"]
    A, B = [list(map(frozenset, x["groups"])) for x in [U, V]]
    ix = {B.index(g): i for i, g in enumerate(A) if g in B}
    for i, g in enumerate(A):
        if g not in B:
            for j, h in enumerate(B):
                if h not in A and (h == image(g, 2) or g == image(h, 256)):
                    ix[j] = i
    ix[B.index({221})] = A.index({252})
    assert sorted(ix.values()) == list(range(232))
    H = [t[:] for t in U["table"]]
    for j, i in ix.items():
        H[i][8] = ix[V["table"][j][8]]
    left = []
    right = []
    for v in range(512):
        a, b = [
            {i for i, g in enumerate(A) if v in g},
            {ix[j] for j, h in enumerate(B) if v in h},
        ]
        left.append(min(a & b or a))
        right.append(min(a & b or b))
    bad, G = simulate(H, [left, right], None)
    assert not bad, bad
    return dict(
        table=H,
        initial=[left, right],
        outputs=G,
        changed=[i for i in range(512) if left[i] != right[i]],
    )
