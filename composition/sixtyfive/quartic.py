"""LXV. Necessary simultaneous signs on the actual irreducible diagonal forms."""

from functools import cache
from itertools import combinations
from math import comb

from ..sixtyfour.quartic_quadric import diagonal_rows
from ..sixtytwo.quartic import modular_rank, words
from ._write import emit

U = 255
CUTS = [a for a in range(128) if a.bit_count() == 4]
HAD = [15, 51, 60, 85, 90, 102, 105]


@cache
def subsets(t, j):
    return [
        sum(1 << i for i in x)
        for x in combinations([i for i in range(8) if t >> i & 1], j)
    ]


def balanced(t, c):
    return (t & c).bit_count() * 2 == t.bit_count()


def cut_lists(n=8):
    # Work up to a change of site names, row order and cut complementation.
    # After the first two cuts there can be repetitions, even of the first.
    variables = [*subsets(U, 2), *subsets(127, 4)]
    full = (1 << len(variables)) - 1
    pairs = (1 << 28) - 1
    contribution = {
        c: sum(1 << i for i, t in enumerate(variables) if balanced(t, c)) for c in CUTS
    }
    allowed = [
        sum(1 << j for j, c in enumerate(CUTS) if balanced(t, c)) for t in variables
    ]

    def append(r, ts, choices):
        if len(r) == n:
            yield r
            return
        need = full ^ ts[len(r) - n + 4] if len(r) >= n - 4 else 0
        while need and choices:
            bit = need & -need
            choices &= allowed[bit.bit_length() - 1]
            need ^= bit
        while choices:
            bit = choices & -choices
            c = CUTS[bit.bit_length() - 1]
            m = contribution[c]
            if len(r) >= 2 or c in [15, 23]:
                x, y, z, w = ts
                yield from append(
                    r + (c,),
                    (x | m, y | x & m, z | y & m, w | z & m),
                    choices if r else (1 << len(CUTS)) - 1,
                )
            choices ^= bit

    # Four-site demands start with one credit. The next cut must bring
    # under-covered sites up to the number that can still be completed.
    yield from append((), (full ^ pairs, 0, 0, 0), 1)


def correction(i, j, t):
    # Bit zero is the constant, all other bits index the matrix of row signs.
    return (t << (1 + 8 * i)) ^ (t << (1 + 8 * j))


def reduce_form(B, x):
    while x > 1:
        k = x.bit_length() - 1
        if k not in B:
            break
        x ^= B[k]
    return x


def impose(B, x):
    x = reduce_form(B, x)
    if x == 1:
        return False
    if x:
        B[x.bit_length() - 1] = x
    return True


def complement_forms(R, t):
    s = t.bit_count() // 2
    donors = [i for i, c in enumerate(R) if balanced(t, c)]
    if len(donors) <= s:
        yield []
        return
    a = donors[0]
    values = [correction(a, i, t) for i in donors[1:]]
    forbidden = {
        sum(
            ((((R[i] ^ R[a]) & u).bit_count()) & 1) << j
            for j, i in enumerate(donors[1:])
        )
        for u in subsets(t, s)
    }
    # Forbid the one-dimensional reading on a pair of complementary words.
    for pattern in sorted(forbidden):
        yield [v ^ ((pattern >> j) & 1) for j, v in enumerate(values)]
    if len(donors) != s + 1:
        return
    # Affine hull of the surviving patterns is cheap in tight sectors.
    allowed = set(range(1 << s)) - forbidden
    if not allowed:
        yield []
        return
    for v in range(1, 1 << s):
        constants = {(v & p).bit_count() % 2 for p in allowed}
        if len(constants) != 1:
            continue
        row = 1 ^ next(iter(constants))
        for j, value in enumerate(values):
            if v >> j & 1:
                row ^= value
        yield [row]
    # In a tight sector, pairing every equal ratio would give an overlap.
    for i, j in combinations(donors, 2):
        u = (R[i] ^ R[j]) & t
        yield [
            correction(i, j, t ^ u),
            correction(i, j, u) ^ ((u.bit_count() // 2) % 2),
        ]


def refuted(R, omit=lambda t: False):
    B = {}
    many = []
    for t in range(1, 256):
        if t.bit_count() % 2 or omit(t):
            continue
        for clause in complement_forms(R, t):
            if not clause:
                return 0
            if len(clause) == 1:
                if not impose(B, clause[0] ^ 1):
                    return 1
            else:
                many.append(clause)
    depth = 2
    while True:
        count = len(B)
        for clause in many:
            if all(reduce_form(B, v) == 0 for v in clause):
                return depth
            pending = [v for x in clause if (v := reduce_form(B, x))]
            if len(pending) == 1 and pending[0] > 1:
                assert impose(B, pending[0] ^ 1)
        if count == len(B):
            raise ValueError((R, "remaining"))
        depth += 1


PANEL = [
    (92, 127),
    (15, 56),
    (114, 75),
    (105, 56),
    (39, 40),
    (83, 80),
    (58, 87),
    (53, 122),
    (102, 47),
    (75, 47),
    (27, 118),
]
NEAR = [
    (15, 3),
    (102, 117),
    (51, 21),
    (83, 123),
    (60, 49),
    (90, 78),
    (92, 94),
    (53, 29),
    (58, 40),
    (85, 4),
]


def phases(pair):
    c, h = pair
    return tuple((-1) ** (h >> j & 1) * 4 ** (c >> j & 1) for j in range(8))


def install(pair):
    c = phases(pair)
    for s in range(5):
        for T in combinations(range(8), 2 * s):
            pick = []
            for S in combinations(T, s):
                pick.append(
                    words()[
                        tuple((1 if j in S else -1) if j in T else 0 for j in range(8))
                    ]
                )
            for row in diagonal_rows(T, c):
                yield [(pick[k], x) for k, x in row]


def defects(panel):
    cs = list(map(phases, panel))
    result = []
    for s in range(5):
        for T in combinations(range(8), 2 * s):
            rank = modular_rank(row for c in cs for row in diagonal_rows(T, c))
            if rank != comb(2 * s, s):
                result.append([list(T), rank])
    return result


SPARES = [(85, 38), (78, 58), (60, 75), (77, 61), (43, 6), (39, 103)]


def loss():
    losses = [0] * len(PANEL)
    initial = [0] * len(PANEL)
    for k in range(2, 9, 2):
        for t in combinations(range(8), k):
            rows = [list(diagonal_rows(t, phases(pair))) for pair in PANEL]
            extra = [row for p in SPARES for row in diagonal_rows(t, phases(p))]
            w = comb(k, k // 2)
            for j, block in enumerate(rows):
                if not block:
                    continue
                core = [r for i, v in enumerate(rows) if i != j for r in v]
                d = w - modular_rank(core)
                initial[j] += d
                if d:
                    losses[j] += w - modular_rank(core + extra)
    assert not any(losses)
    return [SPARES, initial, losses]


def exact(cuts, t):
    # Gaussian rank by exact cross-multiplication, deleting a common integer
    # factor after each operation. Needed only on the two small residual sectors.
    from math import gcd

    pivots = {}
    for c, h in cuts:
        # Recover the complex unit on each chosen subset by the parity at each edge.
        if not balanced(sum(1 << j for j in t), c):
            continue
        sets = [sum(1 << j for j in S) for S in combinations(t, len(t) // 2)]
        skeleton = [1] * 8
        for j in t[: len(t) // 2]:
            skeleton[j] = 4
        for row in diagonal_rows(t, skeleton):
            v = {}
            for k, x in row:
                S = sets[k]
                pos = ((c & S).bit_count() + 2 * (h & S).bit_count() + 2 * (x < 0)) % 4
                v[k] = [(1, 0), (0, 1), (-1, 0), (0, -1)][pos]
            while v:
                j = min(v)
                if j not in pivots:
                    pivots[j] = v
                    break
                a, b = v[j]
                g = pivots[j]
                m, n = g[j]
                v = {k: (r * m - t0 * n, r * n + t0 * m) for k, (r, t0) in v.items()}
                for k, (u, w) in g.items():
                    x, y = v.get(k, (0, 0))
                    z = x - u * a + w * b, y - u * b - w * a
                    if z == (0, 0):
                        v.pop(k, None)
                    else:
                        v[k] = z
                d = gcd(*(p for z in v.values() for p in z))
                if d > 1:
                    v = {k: (x // d, y // d) for k, (x, y) in v.items()}
    return len(pivots)


def run():
    full = list(cut_lists())
    sparse = [1, 3, 7, 15, 23]
    assert len(full) == 24 and not defects(PANEL)
    return {
        "panels": [PANEL, NEAR],
        "defects": [[], defects(NEAR)],
        "exact": [exact(NEAR, tuple(t)) for t, d in defects(NEAR)],
        "loss": loss(),
        "cuts": full,
        "eight": [refuted(R) for R in full],
        "seven_parity": [
            [a, refuted(HAD, lambda t, a=a: (a & t).bit_count() % 2 == 0)]
            for a in sparse
        ],
        "seven_unbalanced": refuted(
            HAD, lambda t: 2 * (t & 7).bit_count() == t.bit_count() - 4
        ),
    }


if __name__ == "__main__":
    emit(run)
