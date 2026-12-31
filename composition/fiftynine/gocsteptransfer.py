"""Return the missing exchange and isolated term to the physical lists."""

from collections import Counter
from itertools import combinations, product

from ..fiftyseven.choicesbase import normalized, past
from .gocstepexchange import endpoints, evaluate, spine
from .gocsteplifts import decode, tensor


def isolated():
    def on(y, z):
        return ((y & 54).bit_count() & 1, bool(z & 4))

    A = [q[2] for q in past(52, "split")["types"]]
    seed = [decode(v[1:]) for v in past(56, "sevenlabels")["packed"]]
    extra = [decode(v[3]) for v in past(58, "rightsets_rank")["flips"]]
    target = tensor(seed[0])
    fixed = (195, 32, 6)
    rest = target ^ tensor([fixed])
    for W in seed + extra:
        assert [q for q in W if any(on(*q[1:]))] == [fixed]
        assert [q for q in W if q[0] == 195] == [fixed]
        assert tensor(W) == target
    for W in A:
        assert [q[1:] for q in W if any(on(*q[1:]))] == [[32, 6]]
    rows = Counter()
    for X, count in Counter(
        tuple(sorted((x, (y, z) == (32, 6)) for x, y, z in W)) for W in A
    ).items():
        for V in combinations(X, 8):
            A0 = {}
            for x, _ in V:
                while x and x.bit_length() in A0:
                    x ^= A0[x.bit_length()]
                if x:
                    A0[x.bit_length()] = x
            rows[len(A0), any(f for x, f in V)] += count
    assert sum(rows.values()) == 132 * 1287
    # Positive projection witness and a scalar control.
    h, k = 6, 17
    assert not any(on(h, k))
    fake = rest ^ tensor([(195, h, k)])
    assert fake ^ tensor([fixed, (195, h, k)]) == target
    return [len(seed), len(extra), [[n, t, c] for (n, t), c in sorted(rows.items())]]


def gate():
    from .passage import rates

    price = rates()[2]
    allv = {w for w, q in price.items() if q <= 1}

    def visit(allowed):
        V = [w for w in allowed if w[:2] == "Aa"]
        seen = set(V)
        for w in V:
            for j in range(7):
                t = w[:j] + w[j + 1] + w[j] + w[j + 2 :]
                if t in allowed and t not in seen:
                    seen.add(t)
                    V.append(t)
        return [len(allowed), len(seen), sum(w.startswith("Bb") for w in seen)]

    return [len(price), visit(allv), visit({p for p in allv if p[:2] != "DC"})]


def pattern(R):
    m = {}
    return tuple(m.setdefault(x, len(m)) for x in R)


def transfer(Q, B, W):
    # Refit the physical sites. Retain the single-replacement tree,
    # its old class ordering, every branch and one distinct ordinal per site.
    J = [x // 8 for x in Q["addresses"]]
    F = [x // 8 for x in Q["fixed"]]
    V = sorted(set(J) | set(F))
    old = [pattern(x[k] for x in B[:6]) for k in V]
    for x in range(6):
        assert [B[x][k] for k in J] == Q["rows"][x]
    choices = [
        [j for j in range(6) if Q["side"][j] == x and not Q["support"][j]]
        for x in range(2)
    ]
    U = list(zip(*([x[j] for j in W] for x in B), strict=True))
    for m in (3, 4, 5, 7, 11, 858, 0):
        pool = {}
        for q, z in enumerate(U):
            if m:
                a = pattern(t % m for t in z)
                pool.setdefault(a, []).append(q)
        for s, t in product(*choices):
            wish = [(*w, w[s], w[t]) for w in old]
            plan = []
            look = []
            used = set()
            for h in wish:
                if m:
                    v = next((x for x in pool.get(h, ()) if x not in used), None)
                    if v is None:
                        break
                    plan.append(v)
                else:
                    for v, z in enumerate(U):
                        if v in used:
                            continue
                        d = dict(zip(z, h, strict=True))
                        if tuple(d[x] for x in z) == h:
                            plan.append(v)
                            look.append(sorted(d.items()))
                            break
                    else:
                        break
                used.add(v)
            if len(plan) != len(wish):
                continue
            adr = [W[q] for q in plan]
            response = [
                [B[i][k] % m if m else wish[j][i] for j, k in enumerate(adr)]
                for i in range(8)
            ]
            New = dict(Q)
            table = [[p[V.index(j)] for j in J] for p in response]
            New["rows"] = table[:6]
            for i, h in enumerate(table):
                A = evaluate(New, h, m or 10)
                assert all(
                    x == (Q["support"][i] if i < 6 else 0) and d <= Q["depth"]
                    for x, d, _ in A
                )
            for i, j in combinations(range(8), 2):
                if (i < 6 and Q["support"][i]) == (j < 6 and Q["support"][j]):
                    continue
                assert (
                    sum(response[i][V.index(g)] != response[j][V.index(g)] for g in F)
                    >= 3
                )
            return [m, s, t, V, adr, response, look]
    return []


def repairs():
    G = spine()
    old = past(58, "observations")["exchange"]
    trials = past(56, "sidebill")["orders"]
    pairs = [(q[0][0], q[0][-1]) for q in past(55, "predecessors")]
    desired = [(0, 5), (1, 423)]
    sets = {
        k: endpoints(G, 428 * k[0], k[1]) for k in sorted(set(pairs) | set(desired))
    }
    out = []
    for (lane, rev, head, panel), trial in zip(old, trials, strict=True):
        K = [j for j in range(18750) if bool(j % 5) == lane]
        if rev:
            K.reverse()
        n = len(K)
        for q, Q in enumerate(panel):
            W = [j for j in range(n // 2, n) if q or (n - 1 - j if rev else j) % 5 == 3]
            rows = [pairs[Q["projection"].index(i)] for i in range(6)] + desired
            B = [[sets[k][x] % 858 for x in K] for k in rows]
            action = transfer(Q, B, W)
            if not action:
                out.append([head, q, [], [], []])
                continue
            m, _s, _t, _V, _adr, _report, look = action
            w = len(Q["addresses"])
            b = (m - 1).bit_length() if m else 3
            bits = Q["cost"][0] - 6 * (10 - b) * w + 10
            if look:
                bits += 8 * (10 + b) * w
            load = (bits + 23) // 24 + 32 * w
            per = Q["cost"][3] + (1 if m else 8) * Q["depth"]
            tariffs = []
            for records, _ in trial[3]:
                for x in zip(*records, strict=True):
                    gain = sum(max(0, t) for t in x) - max(0, sum(x)) - 28 * per
                    tariffs.append(
                        [
                            gain,
                            *[
                                (j * 32 * len(W) + load) // gain + 1
                                if gain > 0
                                else None
                                for j in (1, 8)
                            ],
                        ]
                    )
            out.append([head, q, action, [bits, load, per], tariffs])
    return out


def run(times=None, inputs=None):
    return normalized({"new": repairs(), "isolation": isolated(), "dc": gate()})
