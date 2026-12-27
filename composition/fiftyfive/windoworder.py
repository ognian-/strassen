"""Three protocols on the same pair of displacement windows of producer 41."""

from collections import Counter, defaultdict
from functools import cache

from ..fiftyfour._clauses import (
    Table,
    pack,
    pack_words,
    recover,
    satisfying,
    unpack,
)
from ..fiftyfour._cutcounts import Prefixes
from ..fiftyfour.countpanels import channels, check
from ..fiftyfour.overlap import audit
from ..fiftythree._expiry import JOBS, actual, physical
from ..fortyseven.common import past
from ..thirtytwo.returns import solve
from ._windows import Space, aggregate, cost, expiry, shape, spectrum, windows


def layout(start, state):
    return [*range(start), *(x + start for x in state), *range(start + len(state), 74)]


def profiles(g, left, witness):
    out = defaultdict(int)
    for t, X in enumerate(g.states):
        if left == 43 and min(X[2:3] + X[4:5], default=g.n) < X[0]:
            continue
        f = layout(left, X)
        k = expiry(tuple(f[j] for j in JOBS))
        witness.setdefault(k, f)
        out[k] |= 1 << t
    return out


def runs(g, left, legal):
    for overlap in (False, True):
        for x, y in windows(g.n, overlap):
            z = g.simultaneous(x, y)
            q = g.serial(x, y, left == 43)
            r = g.serial(y, x, left == 43)
            z &= legal
            q &= legal
            r &= legal
            assert not z & ~(q & r)
            if not overlap:
                assert z == q == r
            yield overlap, x, y, (z, q, r)


def collect(n, decisions, witness, groups):
    h = Space(n)
    counts = Counter()
    for l in range(43, 75 - n):
        P = profiles(h, l, witness)
        V = [(spectrum(k), cost(k), m) for k, m in P.items()]

        @cache
        def result(mask, V=V):
            d = aggregate(frozenset(s for s, fee, p in V if mask & p))
            v = tuple(min(fee[i] for s, fee, p in V if mask & p) for i in range(2))
            return decisions.setdefault(d, len(decisions)), v

        for overlap, x, y, m in runs(h, l, sum(P.values())):
            a, b, c = (result(z) for z in m)
            if l == 43:
                assert b == result(h.serial(x, y, False)) and c == result(
                    h.serial(y, x, False)
                )
            if not overlap:
                assert a == b == c
            record = groups.setdefault(
                (overlap, a, b, c),
                [Counter(), [(l + x[0], l + x[1], x[2]), (l + y[0], l + y[1], y[2])]],
            )
            record[0][n] += 1
            counts[overlap] += 1
        result.cache_clear()
    return sorted(counts.items())


def table(K, T):
    y = 0
    for q in K:
        assert unpack(pack(q)) == q
        y |= satisfying(pack(q) ^ ((1 << 18) - 1), T)
    return y


def parts(T, truth):
    results = []
    for b in range(8):
        mask = T.T
        for i, v in enumerate(truth):
            mask &= v if b >> i & 1 else ~v
        if not mask:
            continue
        assert b in (0, 2, 4, 6, 7)
        word = (mask & -mask).bit_length() - 1
        results.append([b, T.price_count(mask), unpack(word)])
    assert sum(x[1] for x in results) == 1 << 31
    return results


def calibration(P, old):
    assert all(v in old for v in P)


def pricesample():
    """First span where all decisions can agree and prices can differ."""
    G = Space(6)
    w = (0, 5, 3), (1, 5, 3)
    _, _, _, peak, pool = physical()
    masks = G.simultaneous(*w), G.serial(*w, False), G.serial(*w[::-1], False)
    answer = []
    alternatives = []
    for z in masks:
        possible = []
        for i, v in enumerate(G.states):
            if z >> i & 1:
                f = layout(55, v)
                possible.append((expiry(tuple(f[j] for j in JOBS)), v))
        alternatives.append(aggregate(frozenset(spectrum(k) for k, v in possible)))
        charges = []
        for t, c in enumerate((2, 3)):
            bill, f = min((cost(k)[t], v) for k, v in possible)
            # A single legal first-window permutation also suffices for both serial cases.
            assert all(abs(j - x) <= 3 for j, x in enumerate(f))
            rows = actual(layout(55, f))
            b, path, _ = solve(rows, pool, peak + c - 2)
            price, detail = audit(rows, path, c)
            assert price == b == bill
            charges.append([c, f, b, path, detail])
        answer.append(charges)
    assert len(set(alternatives)) == 1
    return answer


def run(times, inputs):
    w = {}
    dec = {}
    groups = {}
    widths = [collect(n, dec, w, groups) for n in range(2, 8)]
    T = Table()
    K = list(dec)
    D = [table(k, T) for k in dec]
    H = [channels(z) for z in D]
    G = Prefixes(14)
    flags = []
    paid = Counter()
    # Canonical expiry profiles are enough both for the tests and the prices.
    for k, f in w.items():
        rows = actual(f)
        assert expiry(tuple(abs(v) - 17 for t, v in rows)) == k
        paid[cost(k)] += 1
    old = {recover(q, T) for q in past(54, "twoblocks")["classes"]}
    outputs = {}

    @cache
    def panel(ids):
        truth = sorted({v for j in ids for v in H[j]})
        cuts, _, p, _, _ = G.solve(truth)
        check(truth, p)
        return cuts, p

    def answers(ids):
        if ids in outputs:
            return outputs[ids][0]
        cuts, p = panel(tuple(sorted(set(ids))))
        s = shape(*(K[i] for i in ids))
        a = parts(T, [D[j] for j in ids])
        index = len(outputs)
        outputs[ids] = [index, ids, s, a, cuts, p]
        return index

    data = []
    for (ov, a, b, c), (f, sample) in groups.items():
        ids = tuple(z[0] for z in (a, b, c))
        if not ov:
            calibration([D[a[0]]], old)
        data.append(
            [ov, answers(ids), [z[1] for z in (a, b, c)], sorted(f.items()), sample]
        )
    for i, k in enumerate(K):
        _cuts, p = panel((i,))
        flags.append([pack_words(k, 4), len(k), T.price_count(D[i]), p])
    return {
        "widths": widths,
        "sample": pricesample(),
        "profiles": sorted(paid.items()),
        "decisions": flags,
        "triples": list(outputs.values()),
        "groups": data,
    }
