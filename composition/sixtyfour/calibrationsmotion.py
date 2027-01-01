"""LXIV. Complete budget partitions, compulsory paid polarity dates and clock timing."""

from functools import cache
from itertools import product

from ..sixtythree.calibrationsmotion import (
    S,
    bits,
    budgets,
    game,
    old,
    prev,
    project,
    statistics,
)
from ._write import emit


def partitions(ids):
    if not ids:
        yield ()
        return
    j = ids[0]
    for rest in partitions(ids[1:]):
        yield ((j,), *rest)
        for k, r in enumerate(rest):
            yield (*rest[:k], (j, *r), *rest[k + 1 :])


def plans():
    ids = tuple(range(4))
    A = list(partitions(ids))
    fixed = [
        (P, *[tuple(t for r in P if (t := tuple(i for i in r if i != j))) for j in ids])
        for P in A
    ]
    concealed = next(w for w in fixed if len(w[0]) == 1)
    hidden = [(P, *concealed[1:]) for P in A]
    informative = [list(partitions(tuple(i for i in ids if i != j))) for j in ids]
    choices = [
        (P, *R)
        for P in A
        if len(P) == 2
        for R in product(*[[p for p in V if len(p) == 2] for V in informative])
    ]
    return fixed, hidden, choices


@cache
def surviving(n, active, mark, cap, G, P):
    pairs = [(mark ^ (1 << j)) & active for j in bits(mark)]
    full = (1 << (1 << n)) - 1
    while True:
        valid = [[prev(n, active, p, cap, g) for p in pairs] for g in G]

        def decide(parts, valid=valid):
            total = full
            for B in parts:
                ok = 0
                for j in range(3):
                    r = full
                    for i in B:
                        r &= valid[i][j]
                    ok |= r
                total &= ok
            return total

        start = decide(P[0])
        if not start:
            return 0
        nxt = tuple(G[j] & decide(P[j + 1]) for j in range(4))
        if nxt == G:
            return start
        G = nxt


def jets():
    fixed, hidden, choices = plans()
    data = []
    for name, n, G in budgets()[1][:2]:
        inputs = []
        for prefix, *_ in old(60, "calibrationsjets")["prefixes"][name]["prices"]:
            W = project(prefix, G)
            for m in range(1 << n):
                if m.bit_count() != 3:
                    continue
                v = (1 << (1 << n)) - 1
                for a, g in W:
                    v &= game(n, a, m, n, g, "after")[-1]
                if v:
                    inputs.append((prefix, m, W))

        def rate(P, inputs=inputs, n=n):
            out = []
            for _, m, W in inputs:
                v = (1 << (1 << n)) - 1
                for a, g in W:
                    v &= surviving(n, a, m, n, g, P)
                    if not v:
                        break
                out.append(v)
            return out

        def cover(W):
            return [[P, rate(P)] for P in W]

        known = cover(fixed)
        rows = [
            [P, rate(P)]
            for P in choices
            if name == "direct"
            and not any(len(P0[0]) == 2 and all(r) for P0, r in known)
        ]
        data.append(
            [name, [(pre, m) for pre, m, _ in inputs], known, cover(hidden), rows]
        )
        print(
            name,
            len(inputs),
            [(len(P[0]), sum(map(bool, v))) for P, v in known],
            len(rows),
            flush=True,
        )
        surviving.cache_clear()
    return data


def slim(M):
    out = []
    for x in sorted(set(M), key=lambda q: (q.bit_count(), q)):
        if not any(y & x == y for y in out):
            out.append(x)
    return out


def combine(A, B):
    return slim(x | y for x in A for y in B)


def days(H, D, M):
    A = {}
    n = len(H)
    for t in reversed(range(n)):
        X = {}
        for (u, v), prior in H[t].items():
            j = (t - u - v) % 2

            def price(f, g, k, A=A, t=t, j=j, u=u, v=v):
                stop = max([0, *[g * G - f * L for G, L, *_ in M]])
                if t + 1 == n:
                    return stop, [0]
                B, C = A[u + 1 - j, v + j], A[u, v]
                cont = B[k] + C[k] - S * (f + g)
                if cont <= stop:
                    return stop, [0]
                return cont, combine(B[3], C[3]) if k == 2 else [0]

            vals = [price(f, g, i)[0] for i, (f, g) in enumerate(prior)]
            f, g = map(sum, zip(*prior, strict=True))
            base, needs = price(f, g, 2)
            ask = sum(vals) - S * (f + g)
            if ask >= base:
                needs = slim([1 << t] + (needs if ask == base else []))
            X[u, v] = (*vals, max(base, ask), needs)
        A = X
    stop = max(0, max(G - L for G, L, *_ in M) * D)
    raw = A[0, 0][2] - 2 * S * D
    value = max(stop, raw)
    return [str(value), value // (2 * D) - S, A[0, 0][3] if raw > stop else [0]]


def flags():
    cases = {v[0]: v for v in old(60, "calibrationsreset")}
    survey = {
        tuple(row[:3]): row[-1][-1] for row in old(63, "calibrationsmotion")["flags"]
    }
    out = []
    common = [0]
    for row in old(61, "calibrationsflags"):
        if not row["dates"]:
            continue
        x, y, *_ = cases[row["x"]]
        H, D = statistics(x, y, cases[x][6], 32)
        for k, m, M, _ in row["dates"]:
            z = days(H, D, M)
            assert z[1] == survey[x, k, m]
            out.append([x, k, m, z])
            common = combine(common, z[-1])
    return [out, common]


def clock():
    W = old(61, "calibrationsclock")
    n, k = W["size"], len(W["early"])
    assert (n, k) == (134, 9)
    rows = []
    for e in range(1, 63):
        t = 2 * e + 1
        counts = []
        for orientation in (False, True):
            totals = [0, 0]
            for cut in range(135):
                for i in range(2):
                    trials = [0, 0]
                    j = e if i else 0
                    while max(trials) <= e:
                        bit = (j < cut) ^ orientation
                        trials[bit] += 1
                        if i and min(trials):
                            j = e - min(trials) if j >= e else j - 1
                        else:
                            j += 1
                    m = sum(trials)
                    totals[i] += m
                    now = trials.index(e + 1)
                    if cut >= t:
                        assert now == 1 - orientation
            counts.append(totals)
        assert (
            counts[0]
            == counts[1]
            == [135 * (e + 1) + e * (e + 1) // 2, 135 * (e + 1) + e]
        )
        rows.append([e, counts[0]])
    return rows


def run():
    return {"jets": jets(), "flags": flags(), "clock": clock()}


if __name__ == "__main__":
    emit(run)
