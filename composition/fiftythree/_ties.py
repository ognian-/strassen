"""Replay a ranked lookahead at a physical cut. Depth counts additional steps."""

from functools import cache

from ..fortysix.compiler import c, model


def simulate(G, tie, rule, d=6, *, lazy=False, read=False):
    """Report charged edge visits, state probes and physical order.

    plain uses d, all extends every light tied choice, first does so once.
    lazy examines eligible choices by the ranking, stopping on first success.
    """
    full, L, E = G[:3]
    x = full
    work = probes = touched = 0
    P = []
    trace = []

    @cache
    def viable(u, rem):
        nonlocal work, probes
        probes += 1
        if not u or rem == 0:
            return True
        for i, v in E(u):
            work += 1
            if read and not P:
                trace.append((u, i))
            if viable(v, rem - 1):
                return True
        return False

    bill = 0
    root = []
    while x:
        n = len(L(x))
        bill += max(n - 14, 0) + max(n - 15, 0)
        edges = E(x)
        work += len(edges)
        options = [
            (len(L(y)), -sum(k == 1 for k in L(y).values()), i, y) for i, y in edges
        ]
        fire = rule == "all" or (not P and rule == "first")
        choices = []
        for a in sorted(options) if lazy else options:
            if lazy and choices and choices[0][0] < a[0]:
                break
            w = work
            ok = viable(a[3], d)
            if not P:
                root.append((a[2], work - w, ok))
            if ok:
                choices.append(a)
                if lazy and (not fire or len(choices) == 2):
                    break
        if not choices:
            break
        light = min(a[0] for a in choices)
        H = [a for a in choices if a[0] == light]
        q = min(H)
        if not P and rule in ("bit", "pay") and len(H) > 1:
            assert read
            if any(i == 62 for u, i in trace):
                if rule == "bit":
                    q = next((a for a in H if a[2] == 23), q)
                else:
                    fire = True
        if fire and len(H) > 1:
            touched += 1
            if lazy:
                # A deeper success implies shallow viability, including any
                # later candidate whose shorter test was skipped.
                q = next(
                    (
                        a
                        for a in sorted(options)
                        if a[0] == light and viable(a[-1], tie)
                    ),
                    None,
                )
                if q is None:
                    break
            else:
                keep = [a for a in H if viable(a[-1], tie)]
                if keep:
                    q = min(keep)
        P.append(q[2])
        x = q[3]
    return [work, not x, P, bill if not x else None, probes, touched], root, trace


def replay(t, path):
    ops, left, _, users = model(t, 0)
    bill = 0
    for i in path:
        bit = 1 << i
        assert bit & left and not ops[i] & left
        live = [k for k, u in users.items() if not k & left and u & (left | 1)]
        assert len(live) <= 17
        bill += max(len(live) - 14, 0) + max(len(live) - 15, 0)
        left ^= bit
    assert not left
    c.replay(t, path)
    return bill


def height_table(G):
    full, _, E, V = G

    @cache
    def height(m):
        return max((1 + height(y) for _, y in E(m)), default=0)

    d = height(full)
    cert = [[i, height(y)] for i, y in E(full)]
    assert (d == 48) == (V(full)[2] < 999)
    height.cache_clear()
    return [d, cert]


def first_difference(graphs, depth=12):
    """Compare entire legal rooted graphs, labelling by the online scores."""
    root = graphs[0][0]
    layer = {root: ()}
    out = []
    for h in range(depth + 1):
        nxt = {}
        for m, p in layer.items():
            R = []
            for _, L, E, _ in graphs:
                R.append(
                    [
                        (i, len(L(y)), sum(a == 1 for a in L(y).values()))
                        for i, y in E(m)
                    ]
                )
            if any(row != R[0] for row in R[1:]):
                return out, p, R
            for i, _, _ in R[0]:
                nxt.setdefault(m ^ (1 << i), (*p, i))
        out.append(len(layer))
        layer = nxt
    return out, (), []
