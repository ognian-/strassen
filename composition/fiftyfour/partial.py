"""Stop at each check, pay all acquisitions and compare with two hindsight policies."""

from collections import Counter
from itertools import product

from ..fiftythree.reentry import account
from ..fortyseven.common import get
from ._steer import FIELDS, C, N, P, Reader
from .common import old

DEFAULT = (8, 48, False, "wait")


def series(Z):
    _f, _a, events, paths, hold = Z
    E = [(bytes(w), bytes.fromhex(v)) for w, v in events]
    return [[E[j] for j in path] for path in paths], hold


def union(m, S):
    width = 1 << (m - 1).bit_length()
    return len({(width + x % m) >> j for x in S for j in range(width.bit_length())})


def optimum(row, m):
    cold = [0] * (N // m)
    ready = [10**9] * (N // m)
    out = []
    for w, _ in row:
        for i in range(len(cold)):
            A = [z for z in w if z // m == i]
            t = min(cold[i], ready[i])
            cold[i], ready[i] = (
                t + m,
                min(t + P(m), ready[i] + len(A) + 1 + union(m, A)),
            )
        out.append(sum(map(min, cold, ready)))
    return out


def legacy(row):
    # Rebuild exact older full-tree quotations and their oracle as a
    # separate check. This policy may pay for a global tree at termination.
    x = 0
    hot = False
    B = P(N)
    log = []
    hist = []
    c, h = 0, B
    for A, V in row:
        w = len(A)
        u = union(N, A)
        q = N - w - (u if hot else C(N, w))
        x = min(B, max(x + q, 0))
        changed = bool(x and (hot or x == B))
        log.append((N, w, u, q, int(hot), int(changed), x, None))
        hot = changed
        c, h = min(c + N, h + w + u), h + w + u
        h = min(h, c + B)
        hist.append(c)
    z = account(log)
    assert c == z[6]
    return hist, z


def summary(keys, weights):
    # Total charge fields are separate from prefix extrema.
    totals = [0] * len(FIELDS)
    peak = [0] * len(FIELDS)
    where = (-(10**9), 0, 0)
    fullpeak = grouppeak = gross = 0
    stopped = ended = 0
    for k, (rows, whole, small) in enumerate(keys):
        freq = weights[k]
        stopped += freq * sum(bool(a[-1]) for a in rows)
        ended += freq * sum(bool(a[4]) for a in rows)
        for t, (a, f, g) in enumerate(zip(rows, whole, small, strict=True)):
            for i, v in enumerate(a):
                if i not in (9, 11, 12):
                    totals[i] += freq * v
                peak[i] = max(peak[i], v)
            cost = N * (t + 1) + a[9]
            assert cost >= g
            fullpeak = max(fullpeak, cost - f)
            grouppeak = max(grouppeak, cost - g)
            where = max(where, (a[9], k, t))
        totals[9] += freq * rows[-1][9]
        totals[11] += freq * rows[-1][11]
        gross += freq * (N * len(rows) + rows[-1][9])
    assert gross == sum(weights.values()) * N * 121 + totals[0] + totals[7] - totals[8]
    return [
        gross,
        totals,
        list(where),
        peak[11],
        peak[12],
        peak[-1],
        fullpeak,
        grouppeak,
        stopped,
        ended,
    ]


def run(times, inputs):
    S = get("steertapes", inputs)["series"]
    base = old("reentry")
    result = []
    for j, Z in enumerate(S):
        K, A = series(Z)
        F = Counter(A)
        whole = [legacy(r) for r in K]
        if j < len(base):
            assert [whole[k][1] for k in A] == base[j][2]
        current = []
        proof = []
        compare = []
        for m in (4, 8, 16, 24):
            small = [optimum(r, m) for r in K]
            compare.append([m, sum(small[k][-1] for k in A)])
            for args in product(
                [m], [0, 8, 16, 48, 96], [False, True], ["wait", "now", "after"]
            ):
                records = []
                for k, r in enumerate(K):
                    obs = Reader(*args)
                    seq = [obs.serve(*v) for v in r]
                    assert max(a[9] for a in seq) <= args[1]
                    assert all(a[-1] == 0 for a in seq) or args[-1] == "after"
                    assert sum(a[4] - a[5] for a in seq) * P(m) == seq[-1][11]
                    records.append((seq, whole[k][0], small[k]))
                    if args == DEFAULT:
                        proof.append(
                            [[*a, c, d] for a, c, d in zip(*records[-1], strict=True)]
                        )
                summary_row = summary(records, F)
                if args == DEFAULT and j == 6:
                    assert (
                        summary_row[-1]
                        - sum(F[k] * bool(G[-1][4]) for k, G in enumerate(proof))
                        == Z[1]
                    )
                current.append([list(args), summary_row])
        result.append(
            [
                len(K),
                sum(whole[k][1][7] for k in A),
                sum(whole[k][1][6] for k in A),
                compare,
                proof,
                current,
            ]
        )
    return {
        "columns": [*FIELDS, "full_hindsight", "block_hindsight"],
        "results": result,
    }
