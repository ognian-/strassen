"""Two opposite movable switches expose four addresses and their complements."""

from ..fortyseven.common import get
from .pairpath import replay, swaps, tour

REQUIRES = ("pairpath",)


def unit(P, j):
    t = j if P[j - 1] < P[j] else -j
    P[j - 1], P[j] = P[j], P[j - 1]
    return t


def build(k):
    m = k - 3
    I = list(range(2 * k))
    if m:
        B = tour(m, False, False)
    else:
        B = {"start": [], "word": [], "read": [0]}
    assert B["read"][0] == 0

    # Label the first and last endpoints of the inner array as pair C.
    # Place pair A across the left cut, B across the opposite one.
    def place(Q, b):
        W = [v + 6 for v in Q]
        return [0, 1, 2, *W[:m], 4 + b, 5 - b, *W[m:], 3]

    Q = B["start"].copy()
    P = I.copy()
    G = swaps(P, place(Q, 0))
    receipts = []
    b = 0
    for i, t in enumerate(B["read"]):
        if i:
            for z in B["word"][B["read"][i - 1] : t]:
                assert unit(Q, abs(z)) == z
            # The last exchange of the changing inner endpoints is
            # itself a reading. Move them to the two middle positions,
            # exchange there and restore the switch at those positions.
            L = place(Q, b)
            left = next(q for q in P[3:k] if q in L[k + 2 : -1])
            right = left ^ 1
            X = [v for v in P if v not in (left, right)]
            W = X[:k] + [left, right] + X[k:]
            assert W[k - 1] == P[k] and W[k + 2] == P[k + 1]
            G.extend(swaps(P, W))
            G.append(unit(P, k + 1))
            receipts.append(len(G))
            G.extend(swaps(P, L))
        menu = "BABAABA" if i else "ABABBABA"
        for c in menu:
            if c == "B":
                b ^= 1
            G.append(unit(P, 1 if c == "A" else k + 1))
            receipts.append(len(G))
        assert P == place(Q, b)
    upper = len(G)
    G.extend(swaps(P, I))
    take = set(receipts)
    hits = {}
    for t, (R, w) in enumerate(replay(I, G), 1):
        if t in take:
            assert w >= 0 and w not in hits, (k, t, w, hits.get(w))
            hits[w] = t
    assert R == I and sorted(hits) == list(range(1 << k))
    return {
        "k": k,
        "prices": [upper, len(G)],
        "word": G,
        "receipt": [hits[w] for w in range(1 << k)],
    }


def run(times, inputs):
    z = get("pairpath", inputs)["prices"]
    out = []
    for r in z[1:]:
        k = r["k"]
        D = build(k)
        active = min(x[0] for x in r["first"])
        D["lower"] = [active + (1 << k) - 1, 2 * active + (1 << k) - 1]
        if k < 10:
            del D["word"], D["receipt"]
        out.append(D)
    return out
