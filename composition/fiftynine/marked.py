"""Priority readout after losing one node, on original and enlarged alphabets."""

from itertools import combinations, permutations

from ..fiftyseven.contextdate import SETS, U, bits, labels, price, spans


def hierarchy(copies):
    # Minimal incompatible singleton requests for a set of helpers.
    B = set(bits(U))
    B.update(U ^ p for p in SETS if p.bit_count() == 3 and not spans(U ^ p))
    for p in SETS:
        if p.bit_count() == 7 and not any(p & b == b for b in B if b.bit_count() > 1):
            B.add(p)
    while True:
        extra = {a | b for a, b in combinations(B, 2) if a & b} - B
        if not extra:
            break
        B.update(extra)
    assert len(B) == 37
    for s in SETS:
        assert all(p.bit_count() == 1 or p & ~s for p in B) == any(
            s & ~v == 0 for v in SETS if v.bit_count() == 6 and spans(v)
        )
    base = len(B)
    signals = [0, 1, 3, 7][: copies + 1]
    if copies == 3:
        signals = [0, 1, 3, 2]
    for v in signals[1:]:
        B.update((v << 9) | s for s in SETS if s.bit_count() >= 2)
    B.update({1 << i for i in range(9, 9 + min(copies, 2))})
    assert all(not a & b or (a | b) in B for a, b in combinations(B, 2))
    for u, v in combinations(bits(U), 2):
        assert len([b for b in B if b & U == u | v]) == copies
    return [copies, len(B), len(B) - base]


# Four ordered positions X,a,e,Y. Each internal node keeps its winner.
TREES = (
    ("Xa", "Xae", "XaeY"),
    ("ae", "Xae", "XaeY"),
    ("ae", "aeY", "XaeY"),
    ("eY", "aeY", "XaeY"),
    ("Xa", "eY", "XaeY"),
)


def least(log, answers, loss):
    required = {
        sum(1 << j for j, (x, y) in enumerate(zip(a, b, strict=True)) if x != y)
        for i, a in enumerate(log)
        for k, b in enumerate(log[:i])
        if answers[i] != answers[k]
    }
    if min(map(int.bit_count, required)) <= loss:
        return None
    for r in range(len(log[0]) + 1):
        for choice in combinations(range(len(log[0])), r):
            mask = sum(1 << x for x in choice)
            if all((t & mask).bit_count() > loss for t in required):
                return choice
    raise AssertionError


def winners(order):
    return [max(m, key=order.index) for tree in TREES for m in tree]


def trajectory():
    original = ["XaeY", "XeaY"]
    P = list(map(winners, original))
    prices = [
        price(257, sum(1 << (ord(c) - 97) for c in "bcdg" + p[1])) for p in original
    ]
    assert set(prices) == {7, 8}
    books = []
    for order in (original, ["".join(v) for v in permutations("XaeY")]):
        lab = [p.index("a") < p.index("e") for p in order]
        readings = list(map(winners, order))
        for route in (
            (0, 1, 2, 3, 4),
            (0, 1, 2, 3),
            (0, 4, 3),
            (3, 2, 1, 0),
            (3, 4, 0),
        ):
            seq = []
            for n in range(1, len(route) + 1):
                qs = [i * 3 + j for i in route[:n] for j in range(3)]
                log = [[v[j] for j in qs] for v in readings]
                bills = []
                for lost in range(3):
                    a = least(log, lab, lost)
                    bills.append(None if a is None else [qs[j] for j in a])
                seq.append(bills)
            books.append([len(order), route, seq])
    single = [
        sum(
            a != b
            for a, b in zip(
                P[0][3 * j : 3 * j + 3], P[1][3 * j : 3 * j + 3], strict=True
            )
        )
        for j in range(5)
    ]
    # Select a pair among the five dates, then erase a winner or a whole date.
    two = []
    for i, j in combinations(range(5), 2):
        two.append([i, j, single[i] + single[j] > 1, min(single[i], single[j]) > 0])
    return {
        "prices": prices,
        "records": P,
        "changes": single,
        "two": two,
        "paths": books,
    }


def run(times, inputs):
    # A parity extension makes every deleted pair answer recoverable.
    pairs = list(combinations(range(6), 2))
    codes = []
    for p in permutations(range(6)):
        word = sum(1 << j for j, (a, b) in enumerate(pairs) if p.index(a) < p.index(b))
        codes.append(word | (word.bit_count() % 2 << len(pairs)))
    assert all(len({x & ~(1 << i) for x in codes}) == 720 for i in range(16))
    return {
        "sets": [hierarchy(k) for k in range(4)],
        "trees": TREES,
        "pentagon": trajectory(),
        "basis": labels(95),
        "readings": len(codes),
    }
