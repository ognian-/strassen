"""Replay each archived compiler bridge with signed forms in the two stores."""

import json
from collections import Counter

from ..fiftythree._cut import bits, past, plan, source
from ..fiftythree._cut import old as before
from ..fiftythree.remove import run as deletions
from ..fortyseven.common import get
from .common import old


def instructions(program, order):
    # Rebuild the live cuts from the ordered signed reads with the six
    # final outputs treated as terminal operands.
    need = set(map(abs, program["outputs"]))
    program_order = []
    for i in reversed(order):
        op, a, b = program["ops"][i - 19]
        assert i in need
        need.remove(i)
        need.update((abs(a), abs(b)))
        program_order.append((set(need), i, op, a, b))
    assert all(1 <= x <= 18 for x in need) and program["mask"] == 219
    return program_order[::-1]


def play(P, I, c, p, X):
    hot = {i: {i - 1: 1} for i in range(1, 19)}
    cold = {}
    writes = loads = bill = 0
    peak = 0

    def read(x):
        return {k: v if x > 0 else -v for k, v in hot[abs(x)].items()}

    assert len(X) == len(I) + 1 and X[-1] == 0
    for g, (live, i, op, a, b) in zip(X, I):
        spill = {s.bit_length() - 1 for s in bits(g)}
        assert spill <= live and len(spill) == max(0, len(live) - c)
        for t in spill - cold.keys():
            cold[t] = hot.pop(t)
            bill += p[1 << t]
            writes += 1
        for t in cold.keys() - spill:
            assert t in live
            hot[t] = cold.pop(t)
            loads += 1
        hot = {t: v for t, v in hot.items() if t in live}
        assert hot.keys() == live - spill and len(hot) <= c
        peak = max(peak, len(hot))
        u, v = read(a), read(b)
        if op == "+":
            for k, t in v.items():
                u[k] = u.get(k, 0) + t
            hot[i] = {k: t for k, t in u.items() if t}
        else:
            assert op == "*" and all(k < 9 for k in u) and all(9 <= k < 18 for k in v)
            hot[i] = {
                18 + 9 * k + j - 9: w * t for k, w in u.items() for j, t in v.items()
            }
    assert not cold and writes == loads
    assert [read(x) for x in P["outputs"]] == [
        {18 + 9 * (3 * (i // 3) + s) + 3 * s + i % 3: 1 for s in range(3)}
        for i in (0, 1, 3, 4, 6, 7)
    ]
    return [peak, writes, loads, bill]


def run(times, inputs):
    # 96 ordered arithmetic ports and six terminal ports, one erased at a time.
    errors = deletions(times, inputs)
    assert json.loads(json.dumps(errors)) == old("remove")
    r = get("serialcuts", inputs)
    b = get("paidcuts", inputs)
    u = get("portcuts", inputs)
    out = []
    orders = dict(before("spells")["controls"])
    for k, (j, c, _S, P) in enumerate(source()):
        obj = plan(past(45, "third")["cases"][j][1:])
        I = instructions(obj, orders[j][str(c)][3])
        stats = Counter()
        for z, (p, w, t) in enumerate(zip(P, old("compiler")[k]["cases"], u[k])):

            def audit(tag, l, X, ops, log, obj=obj, I=I, c=c, p=p, w=w, stats=stats):
                X = list(X)
                assert len(log) == len(ops) + 1
                for d, h in enumerate(log):
                    if d:
                        a, e, s, v = ops[d - 1]
                        for i in range(a, e + 1):
                            assert X[i] & s and not X[i] & v
                            X[i] ^= s | v
                    peak, n, m, cost = play(obj, I, c + l, p, X)
                    assert cost == w["bills"][l] + h
                    stats[tag, l, h, peak, n, m] += 1
                return X

            for extra, n, log, trial in t["tests"]:
                if trial is None:
                    continue
                _L, moves, ledger = trial
                Y = [
                    audit("selected", l, X, moves[l], ledger[l])
                    for l, X in enumerate(w["paths"])
                ]
                assert all(not y & ~x for x, y in zip(*Y))
            if w.get("exchanges"):
                for l, X in enumerate(w["paths"]):
                    for tag, Q in [
                        ("prior", zip(w["exchanges"][l], w["intermediate"][l])),
                        ("reorder", t["reordered"][l]),
                    ]:
                        T = X
                        for ops, h in Q:
                            T = audit(
                                tag, l, T, ops, ([0, *h] if tag == "prior" else h)
                            )
            if not z:
                continue
            for l, s in enumerate(r[k]["cases"][z - 1]["sides"]):
                for h in s["steps"]:
                    for v in h["searches"]:
                        for _, X, ops, log in v["joined"]:
                            audit("serial", l, X, ops, log)
                U = b[k]["cases"][z - 1]["sides"][l]
                for _, a, e, h, X, ops, log in U["contacts"]:
                    audit("contact", l, X, ops, [0, *log])
                for V in U["tests"]:
                    if "route" in V:
                        X, ops, log = V["route"]
                        audit("batch", l, X, ops, [0, *log])
        v = errors[k]["deletions"]
        assert len(v) == 102 and all(sum(d[-1]) for d in v)
        out.append(
            {
                "program": j,
                "capacity": c,
                "failed": len(v),
                "differences": sum(sum(d[-1]) for d in v),
                "checks": sorted(stats.items()),
            }
        )
    return out
