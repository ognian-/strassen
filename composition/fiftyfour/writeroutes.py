"""Follow the minimizing common and local words at literal output and input addresses."""

import numpy as np

from ..fiftythree.rigidboxes import evaluation
from ..fortyseven.common import get
from ._menus import Planner
from ._paired import canonical, coordinate_matrices, factors, groups, pack
from ._writecost import bases, binary, costs, junction, word
from .writecensus import TESTS
from .writeplans import KINDS


def state(c, F):
    X, _Y, H = coordinate_matrices(c, F)
    x = bases(len(c))[0].index(binary(X.T))
    K = sorted(range(len(c)), key=lambda i: pack(X[i]))
    G = groups(F)
    p = []
    slots = []
    for s, k in G.items():
        p.append(bases(len(k))[0].index(binary(H[s][0])))
        slots.append(
            [k[i] for i in sorted(range(len(k)), key=lambda t: pack(H[s][0][:, t]))]
        )
    return x, p, K, slots


def follow(c, x, p, P, plan, first):
    """Output type 0 is a local addition. 1/2/3 are all/only 15/all but 15."""
    F = word(c, x, p)
    G = groups(F)
    D = costs(c)
    T = evaluation(canonical(c))
    saved = []
    priced = P.value(plan, p)
    stages = []

    def step(tag, i, j):
        assert i != j
        old = factors(F)
        if tag == 0:
            assert np.array_equal(F[i][0], F[j][0])
            F[i][2][:] ^= F[j][2]
            F[j][1][:] ^= F[i][1]
        else:
            for s, b, w in F:
                if tag == 2 and pack(s) != 15 or tag == 3 and pack(s) == 15:
                    continue
                for d in (len(c), 3 * len(c)):
                    w[d + i] ^= w[d + j]
                    b[d + j] ^= b[d + i]
        cost = sum(
            (u ^ v).bit_count()
            for a, b in zip(old, factors(F), strict=True)
            for u, v in zip(a, b, strict=True)
        )
        assert np.array_equal(evaluation(F) % 2, T)
        saved.append([tag, i, j, cost])
        return state(c, F)

    q, r, K, index = state(c, F)
    assert q == x and p == r
    while True:
        t = plan.steps
        stages.append([x, len(saved)])
        if t:
            a = t[0]
            y = int(P.link[x, a])
            pre = P.replay(y, t[1:], plan.goal, first)
        for l, (s, (d, charge)) in enumerate(zip(G, P.data, strict=True)):
            u = p[l]
            if t:
                B = pre.fee[P.pos[l] : P.pos[l + 1]]
                if l == P.allowed and P.act[x, a, 0] >= 0:
                    B = B[P.act[x, a]]
                target = int(np.argmin(d[x, u] + charge[x, a] + B)) if not first else u
            else:
                target = int(P.Z[plan.goal, l])
            while u != target:
                want = int(d[x, u, target])
                h = len(G[s])
                moves, link = junction(h)
                for k, v in enumerate(link[u]):
                    i, j = index[l][moves[k][0]], index[l][moves[k][1]]
                    toll = np.count_nonzero(F[j][2]) + np.count_nonzero(F[i][1])
                    if want == toll + int(d[x, v, target]):
                        q, r, K, index = step(0, i, j)
                        break
                else:
                    assert P.skip and s == 15
                    for b, (i, j) in enumerate(junction(len(c))[0]):
                        v = P.act[x, b, u]
                        if v >= 0 and want == D[15][1][x, b, u] + d[x, v, target]:
                            q, r, K, index = step(2, K[i], K[j])
                            break
                    else:
                        raise ValueError("missing first local move")
                u = p[l] = int(v)
                assert q == x and r == p and want == saved[-1][-1] + d[x, u, target]
        if not t:
            break
        tag = 1
        if P.act[x, a, 0] >= 0:
            tag = 3
            p[P.allowed] = int(P.act[x, a, p[P.allowed]])
        i, j = junction(len(c))[0][a]
        q, r, K, index = step(tag, K[i], K[j])
        assert r == p and q == y
        plan = pre
        x = y
    assert sum(v[3] for v in saved) == priced
    return {
        "cost": priced,
        "stages": stages,
        "split": int(plan.goal),
        "steps": saved,
        "intact": K,
    }


def solve(c, H, key, x, p):
    skip, goal, first = KINDS.get(key, (key == "enhanced", "free", False))
    P = Planner(c, skip)
    if key in H:
        candidates = [P.replay(x, t, z, first) for t, z in H[key][x]]
    else:
        candidates = [P.stop(x, z) for z in range(len(P.Z) if key != "fixed" else 1)]
    plan = min(candidates, key=lambda t: (P.value(t, p), len(t.steps)))
    row = follow(c, x, p.copy(), P, plan, first)
    if goal == "physical":
        assert row["stages"][-1][0] == 0
    return row


def run(times, inputs):
    S = get("writecensus", inputs)
    H = get("writeplans", inputs)
    L = get("onerow", inputs)
    rare = []
    for x, p, v, moves in L["exceptions"]:
        out = solve((0, 0, 0), H["000"], "subset", x, p)
        assert v == out["cost"]
        rare.append([x, p, out])
    panels = {}
    for C in ["000", "001", "003", "012"]:
        c = tuple(map(int, C))
        rows = {}
        for name, (delta, x, p, fees) in S[C]["top"].items():
            if "-" not in name or not delta:
                continue
            routes = {}
            for key in name.split("-"):
                if key not in ("matching", "relaxed"):
                    r = solve(c, H[C], key, x, p)
                    assert r["cost"] == fees[TESTS.index(key)]
                    routes[key] = r
            rows[name] = [x, p, routes]
        panels[C] = rows
    return {"rare": rare, "panels": panels}
