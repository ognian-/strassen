"""Simultaneous date vectors by base-twelve shifts on all mixed dependency graphs."""

from ..thirtytwo import walsh
from ..thirtyfour.common import get, past


def dates(times, inputs, condition, fourth=2):
    panel = iter(
        zip(
            get("links")["walsh"],
            past(32, "walsh"),
            get("links", inputs)["result"],
            strict=True,
        )
    )

    def all_dates(record, ctrl, groups, early):
        old, ref, new = next(panel)
        assert len(groups) == ref["graphs"]
        free = old["free"] + [new["third"]]
        if fourth:
            extra_label = next(j for j, q in new["choices"] if q and j not in free)
            free.append(extra_label)
            if fourth == 2:
                free.append(
                    next(
                        j
                        for j, (a, b, _) in enumerate(record["ops"], 17)
                        if extra_label in (abs(a), abs(b))
                        and {abs(a), abs(b)} <= set(range(25)) | set(free)
                    )
                )
        gate = free[-1]
        free.extend([27 if gate == 59 else 28, 54])
        radix = 9 + len(free)
        root, _, _, t, _, last = record["mixed"]
        assert (root, t, last) == (19, 22, 24)
        tail = record["ops"][8:]
        suffix = [j for j in ref["suffix"] if j not in free]

        def mask(row):
            a, b, _ = row
            return ((1 << abs(a)) | (1 << abs(b))) & ~1

        extra = [(j, mask(tail[j - 25])) for j in free]
        ends = sum(1 << abs(i) for i in record["outputs"])
        need = ends
        for j in reversed(suffix):
            assert need >> j & 1 and need.bit_count() <= 21
            need = (need ^ (1 << j)) | mask(tail[j - 25])
        full = (255 << 17) | sum(1 << j for j in free)
        assert not need & ~(full | 131070)
        found = 0
        plans = []
        sizes = 0
        # A partial date vector is an index, so adjoining one new
        # distinct date is a single shift of the entire set of vectors.
        gatebit = 1 << gate
        gated = sum(1 << free[-2 + j] for j in range(2) if condition >> j & 1)
        for deps, (key, n) in groups.items():
            items = [
                (1 << i, x, radix ** (i - t) if t <= i <= last else 0)
                for i, x in [*enumerate(deps, 17), *extra]
            ]
            layer = {full: 1}
            for position in range(1, radix):
                step = {}
                sizes += len(layer)
                for rem, dates in layer.items():
                    live = need
                    for bit, args, _ in items:
                        if rem & bit:
                            live |= args
                    if (live & ~rem).bit_count() > 21:
                        continue
                    for bit, args, scale in items:
                        if rem & bit and not rem & args:
                            if rem & gatebit and bit & gated:
                                continue
                            q = rem ^ bit
                            step[q] = step.get(q, 0) | (dates << (scale * position))
                layer = step
            if layer:
                z = layer[0]
                if z & ~found:
                    p = walsh.w.x.Program(16)
                    p.ops = record["ops"][:2] + key + tail
                    p.outputs = record["outputs"]
                    p.check()
                    bills = [
                        walsh.w.charge.old.prev.program(
                            dict(record, ops=p.ops, ledger=p.ledger()), k, False
                        )
                        for k in (0, 8)
                    ]
                    plans.append([key, z & ~found, bills])
                found |= z
        stamps = [
            [i % radix, i // radix % radix, i // radix**2]
            for i in range(radix**3)
            if found >> i & 1
        ]
        assert all(min(v) > 0 and len(set(v)) == 3 for v in stamps)

        def dominates(a, b):
            return all(x <= y for x, y in zip(a, b))

        olddates = [v[0] for v in ref["rows"]]
        better = [v for v in stamps if not any(dominates(a, v) for a in olddates)]
        lost = [v for v in olddates if not any(dominates(a, v) for a in stamps)]
        slack = min(max(x - y for x, y in zip(v, early)) for v in stamps)
        return dict(
            **(dict(free=free) if fourth else {}),
            graphs=len(groups),
            states=sizes,
            dates=stamps,
            better=better,
            lost=lost,
            slack=slack,
            proofs=plans,
        )

    return walsh.run(times, inputs, all_dates)


def worker(k):
    from ..campaign34 import ARCHIVE

    return dates({}, ARCHIVE, k)


def run(times, inputs):
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(4) as pool:
        return list(pool.map(worker, range(4)))
