"""Independent counts for partial tests, cold leases, discarded credits and every miss."""

from collections import Counter, OrderedDict
from functools import cache

from ..fiftythree._frames import expand
from ..fortyseven.common import get
from ._chartstream import extra
from .chartlearn import signature


def orders(F):
    x = F["known"]
    g, t = F["general"]["grid"], F["general"]["ten"]
    out = [[], x["best"][1], x["natural"][1]]
    for l, k in ((g, "best"), (t, "best"), (g, "natural"), (t, "natural")):
        seq = l[k][1]
        assert seq[0] == 1
        out.append([v >> 1 for v in seq])
    return out


def evaluate(mask, seq):
    for j, u in enumerate(seq):
        if u and not mask >> (u - 1) & 1:
            return j + 1, False
    return len(seq), True


def prediction(lane, seq, cap, s, q, direct):
    W = sum(1 << (i - 1) for i in set(seq[:q]) if i)
    total = Counter(dict(lane["total"]))
    early = 0
    bypass = 0
    for m, c in total.items():
        price, result = evaluate(m, seq[:q])
        early += c * price
        bypass += c * (not result)
    late = 0
    fresh = sum(total.values()) - bypass
    if cap:
        h, _g, _l, marked, *m = lane["rows"][6 * W + 2 * (96, 283, 2331).index(cap) + s]
        misses = Counter(dict(zip(m[::2], m[1::2], strict=True)))
        assert h + sum(misses.values()) == fresh
    else:
        h = marked = 0
        misses = Counter({u: c for u, c in total.items() if u & W == W})
    if not direct:
        for m, c in misses.items():
            price, result = evaluate(m, seq[q:])
            assert result == (m == 127)
            late += c * price
    return {
        "hits": h,
        "markedHits": marked * s,
        "misses": sum(misses.values()) if cap else 0,
        "bypass": bypass,
        "early": early,
        "late": late,
        "direct": sum(misses.values()) * direct,
        "negativeHits": fresh - total[127] - sum(misses.values()) + misses[127],
        "keys": fresh if cap else 0,
        "approvals": total[127],
    }


def audit(data, lanes, F):
    checks = raw = 0
    for (l, m, c, s, q, d, g), v, _ in data["rows"]:
        row = dict(zip(data["fields"], v, strict=True))
        assert row["approvals"] * 2 == row["queries"]
        if g:
            assert not c
            raw += 1
            continue
        expected = prediction(lanes[l], F[m], c, s, q, d)
        for k, r in expected.items():
            assert row[k] == r, (l, m, c, s, q, d, k, r, row[k])
        checks += 1
    return [checks, raw]


@cache
def answer(u):
    return signature(expand(u))


def cold(W, seq, q, split, direct=False):
    B = [OrderedDict(), OrderedDict()]
    t = Counter()
    for flag, u, y in W:
        t["queries"] += 1
        t["approvals"] += y
        m = answer(u)
        cost, ok = evaluate(m, seq[:q])
        t["early"] += cost
        if not ok:
            t["bypass"] += 1
            assert not y
            continue
        b = int(flag and split)
        cap = (24 if b else 72) if split else 96
        bank = B[b]
        t["keys"] += 1
        if u in bank:
            assert bank[u] == y
            t["hits"] += 1
            t["negativeHits"] += not y
            t["marked"] += flag
            t["markedHits"] += flag and split
            bank.move_to_end(u)
            continue
        t["misses"] += 1
        if direct:
            t["direct"] += 1
            assert y == (m == 127)
        else:
            cost, ok = evaluate(m, seq[q:])
            t["late"] += cost
            assert ok == y
        if len(bank) == cap:
            t["evictions"] += 1
            bank.popitem(last=False)
        bank[u] = y
    t["discarded"] = sum(map(len, B))
    return t


def bill(r):
    return sum(r[k] for k in ("early", "late", "keys", "misses"))


def rent(table):
    credit = 0
    total = Counter()
    action = []
    for pair in table:
        mode = int(credit >= 24)
        row = pair[mode]
        credit = credit - 24 * mode + row["marked"]
        total.update(row)
        action.append([mode, row["marked"], credit, bill(row)])
    fixed = [sum(bill(p[s]) for p in table) for s in (0, 1)]
    oracle = sum(min(map(bill, p)) for p in table)
    # Quota is a reservation of credit, listed separately. Every surviving key
    # gets the flag test, every marked hit gets an update, including on the tail.
    overhead = total["keys"] + total["marked"] + len(action) + sum(p[0] for p in action)
    assert total["marked"] == credit + 24 * sum(p[0] for p in action)
    return [fixed, oracle, bill(total), overhead, total, action]


def replay(data, params):
    cases = list(extra())

    def blocks(l):
        w = cases[l - 3]
        return [w[i : i + 4096] for i in range(0, len(w), 4096)]

    @cache
    def invoices(l, m, s, q, d):
        return [cold(v, params[m], q, s, d) for v in blocks(l)]

    for (l, m, _n, s, q, d, _raw), v, _ in data["rows"]:
        row = dict(zip(data["fields"], v, strict=True))
        total = sum(invoices(l, m, s, q, d), Counter())
        for k in (
            "hits",
            "misses",
            "approvals",
            "early",
            "late",
            "queries",
            "bypass",
            "markedHits",
            "negativeHits",
            "keys",
            "direct",
            "evictions",
            "discarded",
        ):
            assert row[k] == total[k], (k, l, m, s, q, d, row[k], total[k])
    books = []
    for l in range(3, 7):
        a = []
        for q in range(7):
            a.append(
                [
                    q,
                    *rent(
                        list(
                            zip(
                                invoices(l, 1, 0, q, 0),
                                invoices(l, 1, 1, q, 0),
                                strict=True,
                            )
                        )
                    ),
                ]
            )
        books.append([l, a])
    invoices.cache_clear()
    return books


def run(times, inputs):
    S = get("screenstacks", inputs)["lanes"]
    F = orders(get("chartlearn", inputs))
    A = get("chartstream", inputs)
    B = get("chartalternating", inputs)
    result = {
        "checks": audit(A, S, F),
        "coldRows": len(B["rows"]),
        "cold": replay(B, F),
    }
    answer.cache_clear()
    return result
