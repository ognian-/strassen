"""Unknown target and a path lift, on a frozen one-replacement reader."""

from functools import cache

from ..fiftyseven.choicesbase import normalized, past


def spine():
    from ..twentysix.paths import graph

    _, edges = graph()
    adj = [[] for _ in range(429)]
    for i, j in edges:
        adj[i].append(j)
        adj[j].append(i)
    for r in adj:
        r.sort()
        assert len(r) == 6
    return adj


def endpoints(adj, root, dest):
    a = adj[root][0]
    out = []

    def visit(prev, u, key, bit, left):
        if not left:
            out.append(key + 858 * bit)
            return
        for v in adj[u]:
            if v == prev:
                continue
            if (
                key in (root + 429, dest)
                or (key < 429 and v == root)
                or v not in adj[key % 429]
            ):
                w = key
            else:
                w = v + 429 * int(key >= 429 or v == dest)
            b = bit ^ int((u == root and v == a) or (v == root and u == a))
            visit(u, v, w, b, left - 1)

    visit(None, root, root, 0, 6)
    return out


def evaluate(Q, dat, m):
    rows = [[a % m for a in v] for v in Q["rows"]]
    sign = sum(1 << j for j, t in enumerate(Q["support"]) if t)
    book = {(c, s, u): j for c, s, u, j in Q["program"]}

    def group(j, e):
        return sum(1 << k for k, r in enumerate(rows) if r[j] == e)

    @cache
    def solve(C, S, U, b):
        if (C | S) & ~sign == 0 or (C | S) & sign == 0:
            return [(int(bool((C | S) & sign)), U.bit_count(), [])]
        j = book[C, S, U]
        p = dat[j] % m
        seen = {}
        for q in [p] if b else [p, -1, *sorted({r[j] for r in rows})]:
            Z = group(j, q)
            for x, d, w in solve(C & Z, (S & Z) | (C & ~Z), U | (1 << j), b or p != q):
                seen.setdefault((x, d), [[j, q], *w])
        return [[x, d, w] for (x, d), w in sorted(seen.items())]

    return solve(63, 0, 0, False)


def menus(Q, allrows, base, extended, prices):
    # Choose the least modulus keeping each full training partition.
    D = [[s[k] for k in allrows] for s in base]
    E = [[s[k] for k in allrows] for s in extended]
    J = [x // 8 for x in Q["addresses"]]
    assert allrows and all(j in allrows for j in J)
    C = [allrows.index(j) for j in J]
    rows = [[x[k] for k in C] for x in D]
    for v, i in zip(rows, Q["projection"], strict=True):
        assert v == Q["rows"][i]
    training = [set(t) for t in zip(*D, strict=True)]
    m = next(
        j
        for j in range(2, 859)
        if all(len({x % j for x in t}) == len(t) for t in training)
    )
    results = []
    for i, data in enumerate(rows):
        if Q["projection"].index(Q["projection"][i]) != i:
            continue
        answers = evaluate(Q, data, m)
        assert all(x == Q["support"][Q["projection"][i]] for x, d, w in answers)
        assert max(d for x, d, w in answers) <= Q["depth"]
    for row in E:
        installed = [row[k] for k in C]
        hits = [i for i, d in enumerate(D) if d == row]
        quotient = [
            i
            for i, d in enumerate(D)
            if all((t - u) % m == 0 for t, u in zip(row, d, strict=True))
        ]
        results.append(
            [
                hits,
                quotient,
                installed,
                evaluate(Q, installed, 858),
                evaluate(Q, installed, m),
            ]
        )
    n = (m - 1).bit_length()
    w = len(J)
    bits = Q["cost"][0] - 6 * (10 - n) * w
    survey = Q["cost"][1]
    load = (bits + 23) // 24 + 27 * w
    per = Q["cost"][3] + Q["depth"]
    tariffs = []
    for rows0, _ in prices:
        for x in zip(*rows0, strict=True):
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
    return [m, [bits, survey, load, per], tariffs, results]


def run(times=None, inputs=None):
    original = past(58, "observations")["exchange"]
    trials = past(56, "sidebill")["orders"]
    cases = past(55, "predecessors")
    panel = past(28, "exchange")["rows"]
    gate = next(b[0] for t, k, b, *_ in past(35, "exchange") if t == "late1" and k == 1)
    assert gate == 22
    late = []
    for q in panel:
        price = q["targets"]["late1"][1][0][0] - q["base"][1]
        if price > gate:
            late.append([q["case"], price])
        else:
            assert any(q["case"] == x[0] for x in cases)
    assert len(late) == 4
    adj = spine()
    pairs = sorted({(v[0][0], v[0][-1]) for v in cases})
    old = [(v[0][0], v[0][-1]) for v in cases]
    extra = sorted({(q[0], q[-1]) for q, p in late})
    G = {(s, y): endpoints(adj, 428 * s, y) for s, y in pairs + extra}
    out = []
    for (lane, rev, head, t), bill in zip(original, trials, strict=True):
        assert bill[:3] == [lane, rev, head]
        keys = [i for i in range(18750) if bool(i % 5) == lane]
        if rev:
            keys.reverse()
        n = len(keys)
        B = {k: [a[i] % 858 for i in keys] for k, a in G.items()}
        oldrows = [B[k] for k in old]
        fresh = [B[k] for k in extra]
        logs = []
        for q, Q in enumerate(t):
            which = [
                j for j in range(n // 2, n) if q or (n - 1 - j if rev else j) % 5 == 3
            ]
            lifted = [G[k] for k in pairs]
            no_twin = []
            for j, row in enumerate(lifted):
                first = next((x for x in which if row[keys[x]] >= 858), None)
                if first is not None:
                    no_twin.append([j, first, row[keys[first]]])
            entry = menus(Q, which, oldrows, fresh, bill[3])
            logs.append([no_twin, entry])
        out.append([lane, rev, head, logs])
    return normalized(
        {"new": late, "old": pairs, "sheets": [adj[0][0], adj[428][0]], "menus": out}
    )
