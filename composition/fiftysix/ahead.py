"""LVI. A weight-26 word and an integral trade against the rectangular code."""

from collections import Counter
from itertools import combinations, product

from ..fiftyfive.turnboard import board, certificates

EXTRA = [
    (11, 1, [53, 41]),
    (11, 2, [53, 43]),
    (12, 1, [22, 54, 41]),
    (28, 11, [39, 53]),
    (33, 0, [67, 4, 70]),
    (34, 32, [68, 71, 3, 19]),
]
CYCLE = [[5, 35], [39], [15, 78], [37], [70]]


def lift(C):
    """Solve over a small auxiliary field and check each equality over Z."""
    piv = {}

    def insert(Y, i=-1):
        row = [10 * int(j in Y) for j in range(92)] + [
            10 * int(i == j) for j in range(len(C))
        ]
        for j in range(92):
            t = row[j]
            if t:
                if j not in piv:
                    assert i >= 0
                    a = pow(t, -1, 211)
                    piv[j] = [z * a % 211 for z in row]
                    return
                row = [(x - t * y) % 211 for x, y in zip(row, piv[j], strict=True)]
        assert i < 0
        # The target columns remain scaled by ten.
        return [(105 - x) % 211 - 105 for x in row[92:]]

    for i, Y in enumerate(C):
        insert(Y, i)
    A = [insert(Y) for Y in CYCLE]
    for Y, R in zip(CYCLE, A, strict=True):
        assert all(
            sum(x for I, x in zip(C, R, strict=True) if j in I) == 10 * (j in Y)
            for j in range(92)
        )
    return A


def protocol(G, D):
    U = D["joint_sites"]
    w = D["dual"]

    def hit(a, b):
        return a == b or (G[U[a]] >> U[b]) & 1

    def legal(I):
        return all(not hit(x, y) for x, y in combinations(I, 2))

    C = [I for I, _ in D["cover"]]
    n = [4 * t for _, t in D["cover"]]
    more = []
    for i, j, X in EXTRA:
        K = Counter(C[i] + C[j])
        K.subtract(X)
        assert min(K.values()) >= 0
        Y = sorted(K.elements())
        n[i] -= 1
        n[j] -= 1
        C.append(X)
        n.append(1)
        more.append(Y)
    A = lift(C)
    N = len(C)
    C.extend(more)
    n.extend([1] * len(more))
    assert min(n) == 1 and sum(n) == 756 and N == 71
    assert all(legal(I) and sum(w[x] for x in I) == 5 for I in C)
    assert all(
        sum(t for I, t in zip(C, n, strict=True) if x in I) == 20 for x in range(92)
    )
    assert all(legal(I + CYCLE[j - 1]) for j, I in enumerate(CYCLE))
    W = [
        (u, v)
        for i, Y in enumerate(CYCLE)
        for u, v in product(Y, CYCLE[(2 * i + 3) % 5])
    ]
    conflicts = []
    for (a, b), (c, d) in combinations(W, 2):
        if hit(a, c):
            assert not hit(b, d)
            if a != c:
                conflicts.append([[a, b], [c, d]])
    assert conflicts
    value = sum(w[a] * w[b] for a, b in W)
    assert value == 26
    B = [
        sum(r[i] * A[(2 * t + 3) % 5][j] for t, r in enumerate(A))
        for i, j in product(range(N), repeat=2)
    ]
    assert max(B) == 525 and sum(B) == 104
    # Compare every integer multiplicity directly. Rows 71…76 were untouched.
    cover = [
        525 * n[i] * n[j] - q
        for (i, j), q in zip(product(range(N), repeat=2), B, strict=True)
    ]
    assert min(cover) >= 0
    demand = 525 * 20**2
    cost = 525 * 756**2 - sum(B) + 100
    assert cost * 25 < demand * 189**2
    return {
        "columns": more,
        "lift": A,
        "pairs": W,
        "deadline": conflicts[0],
        "conflicts": len(conflicts),
        "dual": value,
        "trade": [sum(B), min(B), max(B)],
        "zero": cover.count(0),
        "price": [cost, demand],
    }


def blocker(S, G, x):
    rows = sorted((t & ~(1 << x) for t in S if not t & G[x]), key=int.bit_count)
    candidates = set()

    def visit(R):
        if any(R & B == B for B in candidates):
            return
        E = next((t for t in rows if not R & t), None)
        if E is None:
            candidates.add(R)
        elif R.bit_count() < 7:
            while E:
                q = E & -E
                E ^= q
                visit(R | q)

    visit(0)
    return sorted(
        B for B in candidates if not any(C != B and C & B == C for C in candidates)
    )


def assign(H):
    # Assign decrement locations to demand locations. They may be reused
    # only for multiple blockers of the same demand.
    if not H:
        return True
    b, x = min(H, key=lambda v: v[0].bit_count())
    while b:
        j = b & -b
        b ^= j
        if assign([(a & ~j, y) for a, y in H if x != y or not a & j]):
            return True
    return False


def scarcity(S, G):
    rows = [(b, x) for x, g in enumerate(G) if g for b in blocker(S, G, x)]
    assert all(b for b, _ in rows)
    cuts = sorted({b for b, _ in rows})
    todo = {0}
    seen = set()
    exceptional = Counter()
    for x, y, z in [(251, 309, 383), (372, 564, 247)]:
        assert not G[x] >> y & 1
        assert any(
            not t & (G[x] | G[y])
            and (t | 1 << x | 1 << y) == (1 << x | 1 << y | 1 << z)
            for t in S
        )
    while todo:
        r = todo.pop()
        seen.add(r)
        H = [(b, x) for b, x in rows if b & r == b and not r >> x & 1]
        if not assign(H):
            targets = {x for b, x in H}
            for x, y, z in [(251, 309, 383), (372, 564, 247)]:
                if (
                    x in targets
                    and y in targets
                    and assign([(b & ~(1 << z), a) for b, a in H if a not in (x, y)])
                ):
                    exceptional[x] += 1
                    break
            else:
                raise ValueError(r)
        if r.bit_count() < 7:
            todo.update(
                d for b in cuts if (d := r | b).bit_count() <= 7 and d not in seen
            )
    return {
        "minimum": sorted(Counter(b.bit_count() for b, _ in rows).items()),
        "demands": len({x for _, x in rows}),
        "unions": sorted(Counter(r.bit_count() for r in seen).items()),
        "paired": sorted(exceptional.items()),
    }


def near(G, D):
    # Can the LV dual be extended by one site or one decrement and two additions?
    U = D["joint_sites"]
    W = {x: n for x, n in zip(U, D["dual"], strict=True) if n}
    outer = [x for x, M in enumerate(G) if M and x not in W]

    def sats(V, s=0, J=()):
        if s == 5:
            yield J
            return
        for i, x in enumerate(V):
            assert s + W[x] <= 5
            yield from sats([y for y in V[:i] if not G[x] >> y & 1], s + W[x], (*J, x))

    S = [sum(1 << i for i in t) for t in sats(list(W))]
    carry = {}
    records = []
    for x in outer:
        cand = [t for t in S if not t & G[x]]
        assert cand
        mandatory = {i for i in W if all(t >> i & 1 for t in cand)}
        for i in sorted(mandatory):
            assert i not in carry
            carry[i] = x
            records.append([x, i, len(cand)])
    # Keep the actual five-fold palette as a separate transfer.
    room = sorted(
        (sum(n for J, n in D["cover"] if all(not G[x] >> U[i] & 1 for i in J)), x)
        for x in outer
        if x not in U
    )
    assert room[0] == (5, 381)
    return {
        "saturated": len(S),
        "seven": scarcity(S, G),
        "sites": len(outer),
        "forced": records,
        "scarce": room[:10],
    }


def run(times, inputs):
    _, G = board()
    D = certificates()
    return {"delay": protocol(G, D), "larger": near(G, D)}
