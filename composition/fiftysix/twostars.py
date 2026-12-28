"""LVI. Two translated stars and three concealed forests, integral after one erasure."""

from collections import Counter, defaultdict
from itertools import combinations_with_replacement, product

from ..fiftyfive.blindsuffix import cuts
from ..fiftyfour._clauses import unpack_words
from ..fiftyfour._compass import BOARDS, packed, suffix_observe
from ..fortyseven.common import get, past
from ..liv_pilot.shells import index, point

REQUIRES = ("threebanks",)


def sender(x, y, r, varying=False):
    m = 2 * r
    a = (x // m) % 2
    b = (y // m) % 2
    c = a ^ b
    u = (m + 1) * (b if varying else c) + x % (m + 1)
    v = 2 * (m + 1) + m * c + y % m
    # Match the -1,+1 convention of blindsuffix, i.e. global sign opposite to paper.
    return u, v


def boundary(x, y, r):
    for i in range(-r, r + 1):
        for j in (-r, r):
            yield x + i, y + j
            if abs(i) < r:
                yield x + j, y + i


def menus():
    """Only public geometry on the 32 fixed labels and all ordered words."""
    by = defaultdict(list)
    for board, op in product(BOARDS, (1, 2, 3)):
        lists = defaultdict(list)
        for t in (1, 2, 3):
            for word in combinations_with_replacement(range(1, 33), t):
                for i in range(t):
                    p, x = word[:i], word[i:]
                    lists[t, p, suffix_observe(board, p, x, op)].append(packed(x))
        for (t, p, z), X in lists.items():
            by[t - len(p)].append(tuple(X))
    return by


def verify(rows, n):
    """Check both signed cut inverses explicitly. Group equal loss cases."""
    reads = Counter()
    num = largest = 0
    for A in rows:
        F = tuple(A)
        num += 1
        largest = max(largest, len(A))
        pos = defaultdict(int)
        neg = defaultdict(int)
        for ix, (a, b) in enumerate(A.values()):
            neg[a] |= 1 << ix
            pos[b] |= 1 << ix

        for i, sign, Q, h in cuts(F, A, n):
            # Indicator of Q has dot +1 (resp -1) on an edge ending
            # (resp starting) in Q only. Verify the entire signed row.
            left = right = 0
            rest = Q
            while rest:
                bit = rest & -rest
                j = bit.bit_length() - 1
                left |= neg[j]
                right |= pos[j]
                rest ^= bit
            assert left ^ right == 1 << i
            assert sign == (1 if right >> i & 1 else -1)
            a = Q.bit_count()
            b = h - a
            # Subtracting the tree indicator gives the other signed inverse.
            # It changes no coefficient, since every edge lies in its own tree.
            reads[a] += b
            reads[b] += a
            reads[min(a, b)] += n - h
    return {
        "lists": num,
        "largest": largest,
        "worst": max(reads),
        "pairs": reads.total(),
        "total": sum(i * t for i, t in reads.items()),
    }


def checks(r, vary):
    m = 2 * r

    # The rooted full shell depends on y mod 2m. An x shift by 2m
    # merely permutes the U labels by the same rotation on both banks.
    def rows():
        for x, y in product(range(2 * m), repeat=2):
            A = {p: sender(*p, r, vary) for p in boundary(x, y, r)}
            assert len(A) == 4 * m
            yield A

    return verify(rows(), 4 * m + 2)


def spiral(vary):
    def rows():
        for i in range(1, 626):
            A = {
                p: sender(*p, 4, vary)
                for p in boundary(*point(i), 4)
                if i < index(*p) <= 625
            }
            if A:
                yield A

    return verify(rows(), 34)


def obstruction(F, A, sizes):
    out = []
    start = 0
    for d in sizes:
        limit = start + d + 1
        data = {}
        full = []
        for i, L in enumerate(F):
            if len(L) < d:
                continue
            bank = tuple(x for x in L if start <= A[x][0] < limit)
            assert len(bank) <= d
            if len(bank) == d:
                full.append(i)
                for j, _, Q, h in cuts(bank, A, limit):
                    assert h == d + 1
                    small = Q >> start
                    if small.bit_count() > d // 2:
                        small ^= (1 << (d + 1)) - 1
                    if small.bit_count() <= 2:
                        data.setdefault(small, (i, bank[j]))
        witness = []
        if d >= 3:
            for z, c in data.items():
                a = z & -z
                b = z ^ a
                if a in data and b in data:
                    witness = [
                        (start + a.bit_length() - 1, data[a]),
                        (start + b.bit_length() - 1, data[b]),
                        c,
                    ]
                    break
        out.append([d, len(full), len(data), witness])
        start = limit
    return out


def run(times, inputs):
    result = []
    for r in range(1, 7):
        pair = [checks(r, v) for v in (False, True)]
        assert pair[0]["worst"] == 4 * r and pair[0] == pair[1]
        result.append(pair[0])
    fixed = spiral(False)
    assert fixed["worst"] == 16 and fixed == spiral(True)
    concealed = []
    lv = {
        m: data
        for m, c, k, N, n, stat, data in past(55, "blindsuffix")["concealed"]
        if c == 2
    }
    for t, F in sorted(menus().items()):
        m, k, *_, data = get("threebanks", inputs)["readers"][t - 1]
        assert m == t
        sizes = [6, 5, 5] if t == 1 else [k // 3] * 3
        A = {v & 32767: (v >> 15 & 2047, v >> 26) for v in unpack_words(data, 5)}
        old = {v & 32767: (v >> 15 & 2047, v >> 26) for v in unpack_words(lv[t], 5)}
        obs = obstruction(F, old, [sum(sizes) // 2] * 2) + obstruction(F, A, sizes)
        n = sum(sizes) + 3
        stat = verify(({x: A[x] for x in f} for f in sorted(set(F))), n)
        assert stat["worst"] == max(sizes)
        concealed.append(
            {
                "length": t,
                "vertices": n,
                "capacity": sizes,
                "columns": len(A),
                "stats": stat,
                "cuts": obs,
            }
        )
    return {"squares": result, "ordered": fixed, "concealed": concealed}
