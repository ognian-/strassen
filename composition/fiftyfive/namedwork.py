"""Pay all probes to choose an internal naming and a later repair together."""

import numpy as np
from scipy.sparse import csr_matrix

from ..fortyseven.common import get, past
from ._paidnames import menus, physical
from .tiechoice import readings

REQUIRES = ("tiechambers",)


def matrices(A, X):
    M = csr_matrix(A)
    return np.stack([(M.multiply(v) @ M.T).toarray() for v in X.T])


def tariff(pair, S, w, cost):
    N, U, V = pair
    T = U * cost + V
    total = (S * cost + w).sum(0)
    # The directional policy is chosen once per leaf. A query debits
    # one further probe on each tuple on that branch, even on rejection.
    n = int(N[0, 0])
    D = np.diagonal(T, axis1=1, axis2=2)
    H = np.array(
        [
            T,
            D[:, :, None] - T,
            D[:, None, :] - T,
            total[:, None, None] - D[:, None, :] - D[:, :, None] + T,
        ]
    )
    prices = H.min(axis=1)
    one = prices[0] + prices[1] + N.diagonal()[:, None]
    zero = prices[2] + prices[3] + (n - N.diagonal())[:, None]
    # Query zero is a constant sentinel for no lookup.
    one[:, 0] -= N.diagonal()
    zero[:, 0] -= n - N.diagonal()
    fee = np.full(len(N), n, dtype=np.int64)
    fee[0] = 0
    direct = one[:, 0] + zero[:, 0] + fee
    charged = one + zero + fee[:, None]
    adaptable = one.min(1) + zero.min(1) + fee
    first = int(adaptable.argmin())
    later = [int(z[first].argmin()) for z in (one, zero)]
    actions = [int(h[:, first, later[i // 2]].argmin()) for i, h in enumerate(H)]
    return [
        int(total.min()),
        int(direct.min()),
        int(charged.min()),
        int(adaptable.min()),
        first,
        later,
        actions,
    ]


def assess(tape, z):
    v = tape["data"]
    X = v[:, 0, 0]
    assert len(X) == 116820
    rows = {r[0]: r for r in z["records"]}
    goal = v[:, 0, 8]
    S = v[:, :, 4:6].sum(2)
    w = v[:, :, 1:3].sum(2)
    assert int(w.max(1).sum()) + 2 * len(X) < 10**9
    assert np.all(S[:, 1::2] <= S[:, ::2])
    assert np.all((v[:, :, 3] == 0) | (v[:, :, 2] == 2048))
    # Physical order over the two representative names attains every
    # symbolic lower bound even on the held original programs.
    service = np.minimum(S[:, 9], S[:, 11])
    assert service.sum() == z["totals"][3] and S[:, 7].sum() == service.sum() + 484
    assert all(c == rows[k][3] for k, c in zip(X, service) if k in rows)
    tests, A = readings(X)
    n = len(X)
    A = np.vstack([np.ones(n, dtype=np.int64), A])
    # Locate the two preinstalled historical predicates.
    f = tests.index([0, [37, 41]]) + 1
    g = tests.index([0, [37, 41, 64]]) + 1
    flag = A[f] & A[g]
    assert [int(A[f].sum()), int(flag.sum())] == [91770, 8145]
    legacy = past(54, "namepolicies")["physical"]
    reports = {}
    coords = np.arange(n)

    def score(name, pick, reads=0):
        chosen = np.broadcast_to(pick, n)
        t = v[coords, chosen].astype(np.int64)
        harm = tape["harm"][coords, chosen].astype(np.int64)
        missed = S[coords, chosen] - goal
        assert np.array_equal(harm.sum(1), missed)
        out = [
            t[:, 1:4].sum(0).tolist(),
            int(reads),
            t[:, 4:8].sum(0).tolist(),
            int((missed == 0).sum()),
            int(missed.sum()),
            harm.sum(0).tolist(),
            np.bincount(chosen, minlength=28).tolist(),
        ]
        reports[name] = out
        return out

    for j in range(28):
        score(str(j), j)
    for j in (0, 1):
        score("old" + str(j), 2 + flag * 2 + j, n + int(A[f].sum()))
    score("reported", np.where(S[:, 9] == service, 9, 11))
    for j, (base, extra, b, c, count) in enumerate(legacy):
        x, y = [
            reports[str(2 * j + 2 + k) if j < 2 else "old" + str(k)] for k in (0, 1)
        ]
        assert (
            x[0][0] == base
            and y[0][1] == extra
            and b == x[2]
            and c == y[2]
            and count == y[3]
        )
    M = [matrices(A, Z) for Z in (np.ones((n, 1), dtype=np.int64), S, w)]
    M[0] = M[0][0]
    menu = []
    for c in (1000, 10000, 1000000000):
        z = tariff(M, S, w, c)
        a, (b, h), decision = z[4:]
        q = A[a]
        pick = np.array(decision)[(1 - q) * 2 + 1 - np.where(q, A[b], A[h])]
        count = int(n * (a > 0) + q.sum() * (b > 0) + (n - q.sum()) * (h > 0))
        out = score(f"paid{c}", pick, count)
        assert sum(out[0][:2]) + out[1] + sum(out[2][:2]) * c == z[3]
        oracle = (S * c + w).argmin(1)
        out = score(f"oracle{c}", oracle)
        menu.append([c, z, int((S * c + w).min(1).sum())])
    return {
        "readings": [None, *tests],
        "names": menus(),
        "actions": reports,
        "paid": menu,
        "joint": int(goal.sum()),
    }


def run(times, inputs):
    z = get("tiechambers", inputs)
    return assess(physical(), z)
