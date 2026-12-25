"""Sender-only measurements and the actual physical labels on the six bits."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations, product
from math import lcm

from ..fiftythree.receipts import schedules
from ..liv_pilot.codes import MESSAGES, PILOT, channel

WIDTHS = (1, 2, 3, 4, 5, 9)
SINGLES = {(i, d): 2**i - d for i in WIDTHS for d in (0, 1, -1)}
FEATURES = sorted(
    set(SINGLES.values()) | {lcm(a, b) for a, b in combinations(SINGLES.values(), 2)}
)
PROBE = ((0, 3), (1, 2), (4, 5))


def matchings(v):
    if not v:
        yield ()
    else:
        for i in range(1, len(v)):
            for rest in matchings(v[1:i] + v[i + 1 :]):
                yield ((v[0], v[i]), *rest)


def trade(pairs):
    z = {
        sum(1 << p[j] for p, j in zip(pairs, t, strict=True)): (-1) ** sum(t)
        for t in product((0, 1), repeat=3)
    }
    return tuple(z.get(m, 0) for m in MESSAGES)


PAIRS = tuple(matchings(tuple(range(6))))
TRADES = tuple(map(trade, PAIRS))


@cache
def relabel():
    # Physical source labels -> restricted-growth labels. Record one
    # actual permutation realizing every orientation of the primitive.
    reps = {}
    ref = trade(PROBE)

    def f(v, p):
        return sum(1 << p[j] for j in range(6) if v >> j & 1)

    for p in permutations(range(6)):
        v = tuple(ref[MESSAGES.index(f(m, p))] for m in MESSAGES)
        if v in TRADES:
            t = TRADES.index(v) + 1
        else:
            t = -1 - TRADES.index(tuple(-k for k in v))
        reps.setdefault(t, []).append(p)
    assert len(reps) == 30 and {len(v) for v in reps.values()} == {24}
    return {i: v[0] for i, v in reps.items()}


def labelled(s, trade_id):
    p = relabel()[trade_id]
    return "".join(str(p[int(i)]) for i in s)


def canonical(s):
    k = {}
    return "".join(str(k.setdefault(i, len(k))) for i in s)


@cache
def graph(seq):
    w, origins, g = channel(seq)
    assert sum(sum(row.values()) for row in origins.values()) == 1100
    return tuple(w[u] for u in MESSAGES), tuple(
        sum(1 << j for j, t in enumerate(MESSAGES) if t in g[u]) for u in MESSAGES
    )


def contract(adj, values):
    groups = defaultdict(int)
    for j, w in enumerate(values):
        groups[w] |= 1 << j
    cells = tuple(groups.values())
    result = []
    for j, x in enumerate(cells):
        a = 0
        while x:
            a |= adj[(x & -x).bit_length() - 1]
            x &= x - 1
        if a & cells[j]:
            return None
        result.append((sum(1 << i for i, y in enumerate(cells) if a & y), cells[j]))
    return tuple(result)


def family():
    cases = {}
    rows = {}
    edgehist = Counter()
    for seq in schedules():
        w, g = graph(seq)
        edgehist[sum(v.bit_count() for v in g) // 2] += 1
        code = {}
        for m in [0, *FEATURES]:
            v = contract(g, [x % m for x in w] if m else MESSAGES)
            if v is not None:
                code[m] = cases.setdefault(v, len(cases))
        rows[seq] = code
    assert {canonical(seq[::-1]) for seq in rows} == rows.keys()
    assert PILOT in rows
    return cases, rows, edgehist


def native_input(cases):
    seq = [" ".join(map(str, row)) for row in TRADES]
    for g in cases:
        seq.append(" ".join([str(len(g)), *(str(i) for t in g for i in t)]))
    return ("\n".join(seq) + "\n").encode()


def expand_code(groups):
    # Canonical binary addresses, ordered first by length.
    code = {}
    x, h = 0, 0
    for g, d in groups:
        assert d >= h
        x <<= d - h
        word = f"{x:0{d}b}" if d else ""
        assert x < 1 << d
        for i, m in enumerate(MESSAGES):
            if g >> i & 1:
                assert m not in code
                code[m] = word
        x += 1
        h = d
    assert x == 1 << h and len(code) == 20
    return code


def check(g, row):
    h, u, c, t, *rest = row
    vals = list(zip(rest[::2], rest[1::2], strict=True))
    code = expand_code(vals)
    for edges, cell in g:
        symbols = {code[m] for j, m in enumerate(MESSAGES) if cell >> j & 1}
        assert len(symbols) == 1
        for i, (_, group) in enumerate(g):
            if edges >> i & 1:
                assert code[MESSAGES[(group & -group).bit_length() - 1]] not in symbols
    lens = list(map(len, code.values()))
    z = TRADES[abs(t) - 1]
    assert sum(lens) == u and max(lens) == h
    assert sum(len(code[m]) * b for m, b in zip(MESSAGES, z, strict=True)) == (
        c if t < 0 else -c
    )
    assert (
        max(
            abs(sum(len(code[m]) * b for m, b in zip(MESSAGES, z, strict=True)))
            for z in TRADES
        )
        == c
    )
    return code
