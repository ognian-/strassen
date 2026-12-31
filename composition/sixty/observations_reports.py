"""One fixed three-valued detector shared across all retention and residue menus."""

from functools import cache

from ..fiftynine.gocstepexchange import endpoints, spine
from ..fiftyseven.choicesbase import past

# Labels not listed take value zero. Binary mode keeps nonzero only.
ONE = (
    27,
    35,
    70,
    92,
    94,
    108,
    115,
    135,
    141,
    164,
    167,
    169,
    179,
    193,
    211,
    225,
    243,
    253,
    285,
    292,
    293,
    341,
    355,
    362,
    434,
    471,
    500,
    516,
    536,
    572,
    587,
    597,
    616,
    622,
    628,
    719,
    742,
    749,
    765,
    827,
)
TWO = (5, 10, 11, 42, 106, 233, 287, 322, 365, 423, 499, 629)


def code(x):
    return int(x % 858 in ONE) + 2 * int(x % 858 in TWO)


def blocks(labels):
    out = {}
    for i, k in enumerate(labels):
        out[k] = out.get(k, 0) | 1 << i
    return tuple(sorted(out.values()))


def policy(physical, sign, d):
    bank = {}
    for j, row in enumerate(physical):
        bank.setdefault(blocks(row), []).append(j)
    group = sorted(bank, key=lambda t: (-len(t), -len(bank[t]), t))
    order = sorted(
        range(len(group)),
        key=lambda i: (
            sum((v & sign).bit_count() * (v & ~sign).bit_count() for v in group[i]),
            i,
        ),
    )

    def done(h):
        return not h & sign or not h & ~sign

    @cache
    def select(C, S, n, U):
        if done(C | S):
            return -1
        if n < 1 or n == 1 and C or n == 2 and not done(C):
            return None
        for i in order:
            g = group[i]
            if U[i] >= len(bank[g]) or n == 3 and any(not done(C & v) for v in g):
                continue
            u = U[:i] + (U[i] + 1,) + U[i + 1 :]
            if all(
                select(C & v, (C & ~v) | (S & v), n - 1, u) is not None for v in (*g, 0)
            ):
                return i
        return None

    initial = (0,) * len(group)
    if select(255, 0, d, initial) is None:
        select.cache_clear()
        return None
    table = {}

    def emit(C, S, n, U, used):
        i = select(C, S, n, U)
        if i == -1:
            return
        k = (C, S, used)
        if k in table:
            return
        g = group[i]
        j = bank[g][U[i]]
        assert j not in used
        table[k] = j
        u = U[:i] + (U[i] + 1,) + U[i + 1 :]
        for v in (*g, 0):
            emit(C & v, (C & ~v) | (S & v), n - 1, u, tuple(sorted((*used, j))))

    emit(255, 0, d, initial, ())
    select.cache_clear()
    return sorted([C, S, list(U), j] for (C, S, U), j in table.items())


def verify(physical, sign, k, table):
    lookup = {(C, S, tuple(U)): j for C, S, U, j in table}
    totals = {}

    def call(i, C, S, U, b):
        if not (C | S) & sign or not (C | S) & ~sign:
            assert (C | S) >> i & 1 and bool(sign >> i & 1) == bool((C | S) & sign)
            totals[len(U)] = totals.get(len(U), 0) + 1
            return
        j = lookup[C, S, U]
        assert j not in U
        row = physical[j]
        true = row[i]
        for x in [true] if b else range(k):
            v = sum(1 << l for l, w in enumerate(row) if w == x)
            call(i, C & v, (C & ~v) | (S & v), tuple(sorted((*U, j))), b or x != true)

    for i in range(8):
        call(i, 255, 0, (), False)
    return [list(q) for q in sorted(totals.items())]


def run():
    adj = spine()
    cases, charts = {}, []
    old = past(58, "observations")["exchange"]
    signed = past(56, "sidebill")["orders"]
    for head, q, rows, plan, _, _ in past(59, "gocstepreader"):
        lane, rev, _, Q = next(t for t in old if t[2] == head)
        bill = next(t for t in signed if t[2] == head)
        k = lane + 2 * int(rev)
        for entries, _ in bill[3]:
            for i, (before, after) in enumerate(entries):
                want = plan[-1] >> Q[q]["projection"][i] & 1
                assert (before > 0) == (after > 0) == bool(want)
        assert plan[-1] < 64 and rows[-2:] == [[0, 5], [1, 423]]
        keys = [j for j in range(18750) if bool(j % 5) == lane]
        if rev:
            keys.reverse()
        n = len(keys)
        W = [j for j in range(n // 2, n) if q or (n - 1 - j if rev else j) % 5 == 3]
        for s, y in rows:
            if (s, y) not in cases:
                cases[s, y] = endpoints(adj, 428 * s, y)
        d = plan[1]
        sign = plan[-1]
        A = [tuple(cases[s, y][keys[j]] for s, y in rows) for j in W]
        G = [blocks(tuple(t % 858 for t in x)) for x in A]
        assert len(set(G)) == plan[0]
        if d == 5:
            assert all(g == blocks(x) for g, x in zip(G, A, strict=True))
        if d == 4:
            assert sign == 9
            assert {blocks([x[i] for i in (0, 1, 3, 5)]) for x in A} <= {
                (3, 12),
                (15,),
                (1, 2, 12),
                (3, 4, 8),
            }
        proofs = []
        for symbols in range(2, 4 if d == 4 else 3):
            depth = 7 - symbols
            M = [tuple(min(symbols - 1, code(t)) for t in x) for x in A]
            T = policy(M, sign, depth)
            assert T
            logs = verify(M, sign, symbols, T)
            assert max(a for a, n in logs) == depth
            ids = sorted({j for c, s, u, j in T})
            proofs.append(
                [
                    symbols,
                    depth,
                    [[j, W[j], keys[W[j]], A[j], M[j]] for j in ids],
                    T,
                    logs,
                ]
            )
        charts.append([head, q, k, rows, sign, d, proofs])
    return {"codes": [ONE, TWO], "menus": charts}
