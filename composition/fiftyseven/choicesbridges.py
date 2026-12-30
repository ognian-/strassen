"""Price a read on every intermediate order, including momentary failures.

Prediction: replacing a compiler pair requires three bad dates. Two measured
stock debts should be able to use the third opening to reduce the peak.
"""

from collections import Counter
from functools import cache
from heapq import heappop, heappush
from itertools import combinations

from ..fiftysix import thirdloan as t
from .choicesbase import archive, normalized, past
from .groups import calendar


def metrics(values):
    # A vertex is an entire program. One edge is a physical adjacent swap.
    @cache
    def neighbors(w):
        return [
            v
            for i in range(len(w) - 1)
            if (v := w[:i] + w[i + 1] + w[i] + w[i + 2 :]) in values
        ]

    labs = t.classes([v for v in values if values[v] == 0])
    records = []
    assert len(labs) == 3
    for A, B in combinations(labs, 2):
        payments = []
        for cap in range(1, 1 + max(values.values())):
            best = {}
            work = []
            for w in A:
                heappush(work, (0, 0, 0, [w]))
            while work:
                n, r, L, path = heappop(work)
                w = path[-1]
                if w in best:
                    continue
                best[w] = (n, r, L)
                if w in B:
                    payments.append([cap, n, r, L, path])
                    break
                for v in neighbors(w):
                    if values[v] <= cap and v not in best:
                        heappush(
                            work,
                            (n + int(values[v] > 0), r + values[v], L + 1, path + [v]),
                        )
        records.append(["".join(sorted(min(x)[:2])) for x in (A, B)] + [payments])
    return records


def bridge(inputs=None):
    p = past(57, "groups", inputs)["schedules"][0]
    comp = calendar(p["marks"], 16)
    prices = {}
    for w, z in comp.items():
        marks = [0, 0, 0]
        for j, c in enumerate(w):
            marks[int(c) // 2] += 1
            q = sum([f, 1 + f, 0][m] for f, m in zip((5, 5, 3), marks, strict=True))
            assert q == z[j + 1]
        prices[w] = (
            sum(w[0] in s or w[1] in s for s in ("01", "23", "45")) if z[2] >= 13 else 0
        )
    assert Counter(prices.values()) == {0: 144, 2: 576}
    M = metrics(prices)
    assert all([a[:4] for a in row[2]] == [[2, 3, 6, 4]] for row in M)
    checked = 0
    for key, k, j, h, d, g, params in t.cases():
        if key != 539:
            continue
        _, legal, _ = t.walks(k, h, d, g, params, True)
        stock = {}
        for w, p in legal.items():
            debt = 0
            for i, (_, _, owed) in enumerate(p):
                if i:
                    debt += (w[i - 1] in "AB") - (w[i - 1] in "ab")
                assert sum(owed.count(q) for q in (2873145, 2868793)) == debt
                if i == 2:
                    stock[w] = debt
        N = metrics(stock)
        checked += 1
    assert checked == 1
    return {"comp": M, "stock": N}


def covers(inputs=None):
    answer = []
    for series in past(57, "outwalk", inputs):
        pairs = series["timing"]["sets"]
        # At time u no prefix can serve two different requests if u has passed
        # their last common cheapest slot. Singletons can always buy a private word.
        full = (1 << 64) - 1
        table = []
        for cut in sorted({v for _, v in pairs}):
            masks = {z for z, v in pairs if v >= cut} | {1 << i for i in range(64)}
            keep = []
            for z in sorted(masks, key=lambda p: (-p.bit_count(), p)):
                if all(z & t != z for t in keep):
                    keep.append(z)
            options = [[z for z in keep if z >> i & 1] for i in range(64)]
            order = sorted(range(64), key=lambda j: len(options[j]))

            @cache
            def seek(mask, order=order, options=options):
                if not mask:
                    return ()
                i = next(i for i in order if mask >> i & 1)
                return min(((z,) + seek(mask & ~z) for z in options[i]), key=len)

            chosen = seek(full)
            seek.cache_clear()
            # Greedy packing is a separately checkable dual lower bound.
            used = 0
            clients = []
            for i in order:
                if not used >> i & 1:
                    clients.append(i)
                    for z in options[i]:
                        used |= z
            assert len(clients) <= len(chosen)
            table.append([cut, chosen, clients])
        answer.append(table)
    return answer


REQUIRES = ("groups", "outwalk")


def run(times=None, inputs=None):
    return normalized({"programs": bridge(inputs), "panels": covers(inputs)})


if __name__ == "__main__":
    archive("bridges", run)
