"""Reprice the two held directions with the old and new clients compulsory."""

from functools import cache

from ..fiftyseven.choicesbase import normalized, past
from .gocstepexchange import endpoints, spine


def menus(A, Q, where):
    # The complete endpoint response on a path induces one partition.
    D = {}
    for i in where:
        s = {}
        for j, row in enumerate(A):
            s[row[i]] = s.get(row[i], 0) | (1 << j)
        D.setdefault(tuple(sorted(s.values())), []).append(i)
    sign = sum(b << j for j, b in enumerate(Q["support"]))
    opp = [
        (1 << j, 1 << k)
        for j in range(8)
        for k in range(8)
        if sign >> j & 1 and not sign >> k & 1
    ]
    full = (1 << len(opp)) - 1
    req = {}
    for P, R in D.items():
        bad = sum(
            1 << l for l, (x, y) in enumerate(opp) if any(w & x and w & y for w in P)
        )
        if bad != full:
            req.setdefault(full ^ bad, []).extend(R)
    # A strictly better alternative may replace one request when at
    # least three actual copies are available. If all three are in
    # the proposed code already, that request is redundant.
    L = [
        s
        for s in req
        if sum(len(r) for t, r in req.items() if s != t and s & t == s) < 3
    ]
    M = [s for s in L if len(req[s]) < 3]
    options = [[s for s in L if s >> j & 1] for j in range(len(opp))]

    @cache
    def fixed(n, a, b, c, counts):
        if not a:
            return ()
        if not n or n == 1 and b or n == 2 and c:
            return None
        w = c or b or a
        j = min(
            (j for j in range(len(opp)) if w >> j & 1), key=lambda j: len(options[j])
        )
        for s in sorted(options[j], key=lambda t: -(t & a).bit_count()):
            u = counts
            if s in M:
                i = M.index(s)
                if counts[i] == len(req[s]):
                    continue
                u = counts[:i] + (counts[i] + 1,) + counts[i + 1 :]
            r = fixed(n - 1, (a & ~s) | b, (b & ~s) | c, c & ~s, u)
            if r is not None:
                return (s, *r)
        return None

    d = len(Q["fixed"])
    while (f := fixed(d, full, full, full, (0,) * len(M))) is None:
        d += 1
        assert d < 16
    fixed.cache_clear()
    assert len(f) == d
    Z = [req[s][f[:i].count(s)] for i, s in enumerate(f)]
    assert len(set(Z)) == len(Z)
    # Keep every reply class. The action is repeatable only up to the
    # number of physical sites which bear this partition.
    G = sorted(D, key=lambda s: (-len(s), max(q.bit_count() for q in s)))

    def pure(s):
        return not s & sign or not s & ~sign

    @cache
    def pick(C, S, h, U):
        if pure(C | S):
            return -1
        if not h or h == 1 and C or h == 2 and not pure(C):
            return None
        for j, P in enumerate(G):
            if U[j] >= len(D[P]):
                continue
            u = U[:j] + (U[j] + 1,) + U[j + 1 :]
            T = {(C & w, (C & ~w) | (S & w)) for w in (*P, 0)}
            if all(
                pick(a, b, h - 1, u) is not None
                for a, b in sorted(T, key=lambda s: -s[0].bit_count())
            ):
                return j
        return None

    h = Q["depth"]
    u = (0,) * len(G)
    while pick(255, 0, h, u) is None:
        h += 1
        assert h < 9
    book = {}

    def submit(C, S, r, U):
        j = pick(C, S, r, U)
        if j == -1:
            return
        key = (C, S, U)
        if key in book:
            return
        book[key] = D[G[j]][U[j]]
        u = U[:j] + (U[j] + 1,) + U[j + 1 :]
        for w in (*G[j], 0):
            submit(C & w, (C & ~w) | (S & w), r - 1, u)

    submit(255, 0, h, u)
    pick.cache_clear()
    L = sorted(set(book.values()))
    tape = []
    for (C, S, U), p in book.items():
        a = sum(1 << L.index(j) for i, k in enumerate(U) for j in D[G[i]][:k])
        tape.append([C, S, a, L.index(p)])
    return [
        len(D),
        h,
        Z,
        [[x[j] for j in Z] for x in A],
        L,
        [[x[j] for j in L] for x in A],
        sorted(tape),
        sign,
    ]


def run(times=None, inputs=None):
    G = spine()
    pairs = [(q[0][0], q[0][-1]) for q in past(55, "predecessors")]
    desired = [(0, 5), (1, 423)]
    sets = {
        k: endpoints(G, 428 * k[0], k[1]) for k in sorted(set(pairs) | set(desired))
    }
    out = []
    for (lane, rev, head, panel), trial in zip(
        past(58, "observations")["exchange"],
        past(56, "sidebill")["orders"],
        strict=True,
    ):
        K = [j for j in range(18750) if bool(j % 5) == lane]
        if rev:
            K.reverse()
        n = len(K)
        for q, Q in enumerate(panel):
            W = [j for j in range(n // 2, n) if q or (n - 1 - j if rev else j) % 5 == 3]
            rows = [pairs[Q["projection"].index(i)] for i in range(6)] + desired
            A = [[sets[k][x] % 858 for x in K] for k in rows]
            plan = menus(A, Q, W)
            _, h, _, _, U, _, program, _ = plan
            w = len(U)
            bits = (
                17 * w
                + 8 * (10 * w + 2)
                + len(program) * (16 + w + (w - 1).bit_length())
            )
            survey = 32 * len(W)
            load = (bits + 23) // 24 + 32 * w
            per = h * (10 + len(program).bit_length())
            tariffs = []
            for records, _ in trial[3]:
                for x in zip(*records, strict=True):
                    gain = sum(max(0, t) for t in x) - max(0, sum(x)) - 28 * per
                    tariffs.append(
                        [
                            gain,
                            *[
                                (j * survey + load) // gain + 1 if gain > 0 else None
                                for j in (1, 8)
                            ],
                        ]
                    )
            out.append([head, q, rows, plan, [bits, survey, load, per], tariffs])
    return normalized(out)
