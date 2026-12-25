"""Optimize storage and expected random retrieval in the physical Pascal streams."""

from collections import Counter, OrderedDict
from random import Random
from time import perf_counter

from ._packing import FORMATS, decoder, encode, optimal, schedule
from ._streams import source
from .common import old


def misses(trace, order, skip=0):
    cache = OrderedDict()
    count = 0
    for i in order:
        for j in trace[i]:
            a = j - skip
            if a not in cache:
                count += 1
            cache[a] = None
            cache.move_to_end(a)
            if len(cache) > 64:
                cache.popitem(last=False)
    return count


def inspect(L, data, addresses, legacy, times):
    start = perf_counter()
    read = decoder(data)
    logical = total = gas = split = words = cross = 0
    trace = []
    old_order = []
    for i, (a, b, _) in enumerate(L):
        u, v, S = read(i)
        assert (u, v) == (a, b)
        lines = []
        orig = []
        for p, k in S:
            assert 8 <= p < p + k <= len(data)
            logical += 1
            total += k
            gas += k + 7
            t = (p + k - 1) // 8 - p // 8
            split += t > 0
            words += 1 + t
            h = (p + k - 1) // 64 - p // 64
            cross += h
            lines.append(p // 64)
            if h:
                lines.append((p + k - 1) // 64)
            if legacy:
                orig.extend([(p - 8) // 64, (p - 8 + k - 1) // 64])
        trace.append(tuple(lines))
        if legacy:
            old_order.append(orig)
    times["sequential_with_accounting"] = (
        times.get("sequential_with_accounting", 0) + perf_counter() - start
    )
    start = perf_counter()
    for i in addresses:
        a, b, _ = read(i)
        assert (a, b) == L[i][:2]
    times["random_checks"] = times.get("random_checks", 0) + perf_counter() - start
    active = [j for j, t in enumerate(L) if t[-1]]
    hits = [
        misses(trace, order)
        for order in [active, active[::-1], range(len(L)), addresses]
    ]
    return [logical, total, gas, split, words, cross, *hits], misses(
        old_order, active
    ) if legacy else None


def audit(logs, R, times):
    controls = {
        (j, k): [count, total, q]
        for j, k, n, w, b, h, sz, count, total, q, *_ in old("slopes")
        if not b and w == list(range(8, 13))
    }
    records = []
    for (n, mode), L in logs.items():
        addresses = list(range(len(L)))
        Random(53 * 10000 + 10 * n + mode).shuffle(addresses)
        for tag in [-1, *range(len(FORMATS))]:
            F = FORMATS[max(0, tag)]
            _d, w, _, fee = F
            legacy = tag < 0
            length = 128 if legacy else R[n, mode][tag][0]
            plan = schedule(L, F, length, legacy)
            data = encode(L, F, length, plan)
            totals, reference = inspect(L, data, addresses, legacy, times)
            count = sum(a[1] for a in plan)
            bits = 8 * (len(data) - 8) - (-count * w % 8)
            price = 64 * (len(data) - 8) + fee * totals[2]
            if legacy:
                assert controls[n, mode] == [count, len(data) - 8, reference]
            else:
                assert [length, price, count, bits] == R[n, mode][tag]
            hist = Counter((u, v) for _, _, u, v in plan)
            records.append(
                [
                    n,
                    mode,
                    len(L),
                    tag,
                    length,
                    len(plan),
                    len(data),
                    count,
                    price,
                    sorted(hist.items()),
                    totals,
                    reference,
                ]
            )
    sums = []
    for tag in [-1, *range(len(FORMATS))]:
        G = [t for t in records if t[3] == tag]
        sums.append(
            [
                tag,
                sum(t[6] for t in G),
                sum(t[7] for t in G),
                [sum(v) for v in zip(*(t[10] for t in G))],
            ]
        )
    return {"header": 8, "formats": FORMATS, "records": records, "summary": sums}


def run(times, inputs):
    logs = source(times, inputs)
    return audit(logs, optimal(logs), times)
