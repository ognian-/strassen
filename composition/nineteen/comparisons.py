"""Measure build, price recovery, replacement and peak memory on unseen tuples."""

import tracemalloc
from array import array
from collections import Counter
from math import ceil
from random import Random
from statistics import median
from time import perf_counter

from .. import chiral_pilot as ch
from ..seventeen import comparisons as prefix
from ..seventeen import schedules as j


class Support:
    def __init__(self, m, adjacent):
        self.m = m
        self.adjacent = adjacent
        self.base = 0
        self.values = Counter()

    def update(self, owners, f, row, sign):
        for u, ids in owners:
            t = u | f
            c = sign * sum(row[k] for k in ids)
            anchor = u >> (t.bit_length() - 1) & 1
            self.base += anchor * c
            prev = anchor
            # Descend so the previous value is the next larger label.
            t0 = t ^ (1 << (t.bit_length() - 1))
            while t0:
                i = t0.bit_length() - 1
                now = u >> i & 1
                if now != prev:
                    key = (t << 4) + i
                    self.values[key] += (now - prev) * c
                    if not self.values[key]:
                        del self.values[key]
                if self.adjacent:
                    prev = now
                t0 ^= 1 << i

    def send(self):
        n = (self.m - 2) * (1 << (self.m - 1)) + 1
        if 2 * len(self.values) + 1 < n:
            keys = array("I", sorted(self.values))
            vals = array("i", (self.values[k] for k in keys))
            keys.append(1 << (self.m + 4))
            return self.base, keys, vals
        dense = array(
            "i",
            (
                self.values[t * 16 + i]
                for t in range(1, 1 << self.m)
                for i in j.indices(t ^ (1 << (t.bit_length() - 1)))
            ),
        )
        return self.base, None, dense


def restore(m, adjacent, msg):
    base, keys, vals = msg
    if keys is None:
        if adjacent:
            return ch.solve(ch.reconstruct(m, vals, False), base)
        a = [[0] * (1 << m) for _ in range(m)]
        v = iter(vals)
        for t in range(1, 1 << m):
            for i in j.indices(t ^ (1 << (t.bit_length() - 1))):
                a[i][t] = next(v)
    else:
        a = [[0] * (1 << m) for _ in range(m)]
        for k, x in zip(keys, vals):
            t, i = divmod(k, 16)
            if adjacent:
                for h in j.indices(t & ((2 << i) - 1)):
                    a[h][t] += x
            else:
                a[i][t] = x
    return ch.solve(a, base)


def experiment(batch, name, mode, stats):
    masks, work, charges = batch

    def support(adjacent):
        groups = list(j.grouped(work).items())
        records = list(zip(j.failures(masks, len(charges)), charges, strict=True))
        state = Support(14, adjacent)
        for f, row in records:
            state.update(groups, f, row, 1)
        return state, groups, records, state.send()

    def measure(method, check_update=False):
        start = perf_counter()
        if method == "greedy":
            r = j.t.optimize(batch, "width", True)
            cost = r["cost"]
            order = r["order"]
            ties = None
            a = b = perf_counter()
            size = 0
        elif method == "prefix":
            table = prefix.prices_from_groups(batch)
            base, v = prefix.encode(table)
            packet = ch.sparse(v)
            size = ch.packet_size(packet)
            a = perf_counter()
            delta, order, ties = prefix.solve(14, ch.unpack(packet))
            cost = base + delta
            b = perf_counter()
        else:
            adj = method == "adjacent"
            state, groups, rows, packet = support(adj)
            a = perf_counter()
            best = restore(14, adj, packet)
            b = perf_counter()
            cost, order, ties = best["cost"], best["order"], best["ties"]
            size = ch.packet_size(packet[1:]) if packet[1] is not None else 4 * len(packet[2])
            state.update(groups, *rows[0], -1)
            state.update(groups, *rows[-1], 1)
            changed = state.send()
            elapsed = perf_counter() - b
            if check_update:
                check = Support(14, adj)
                for f, z in rows[1:] + [rows[-1]]:
                    check.update(groups, f, z, 1)
                if changed != check.send():
                    raise ArithmeticError("replacement")
        return (cost, list(order), ties, size), (
            a - start,
            b - a,
            elapsed if method in ("adjacent", "anchor") else None,
        )

    results = {}
    timing = stats.setdefault(name, {})[mode] = {}
    for method in ("greedy", "prefix", "anchor", "adjacent"):
        runs = [measure(method, i == 0) for i in range(3)]
        if len({str(s) for s, t in runs}) != 1:
            raise ArithmeticError("determinism")
        tracemalloc.start()
        measure(method)
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        cost, order, ties, size = runs[0][0]
        if method == "greedy":
            results["greedy"] = cost
        elif method == "prefix":
            results.update(price=cost, order=order, ties=ties)
        elif (cost, order, ties) != (results["price"], results["order"], results["ties"]):
            raise ArithmeticError("optimum")
        results[method + "_bytes"] = size
        build, read, update = [
            None if a[0] is None else median(a) for a in zip(*(t for s, t in runs))
        ]
        timing[method] = dict(build=build, decode=read, update=update, peak=peak)
        if method != "greedy" and mode == "calibrated" and results["greedy"] > cost:
            overhead = build + read - timing["greedy"]["build"]
            timing[method]["reuses"] = max(1, ceil(1e9 * overhead / (results["greedy"] - cost)))
    return results


def run(times, inputs):
    result = []
    rng = Random(19190)
    g, roots, _ = j.p.graph()
    cal = j.calibration()
    for name in ("box", "late", "shift", "mixed", "perturb0", "perturb1", "perturb2", "perturb3"):
        qs = (
            j.perturb(rng)
            if name.startswith("perturb")
            else [j.population(rng, name, rng.choice([4, 32, 128])) for _ in range(48)]
        )
        start = perf_counter()
        masks, work, width = j.t.compile_batch(g, roots, qs)
        a = perf_counter()
        cost, _ = j.e.charge(g, [dict(zip(j.ascii_lowercase, q)) for q in qs], cal)
        times[name] = dict(acquire=a - start, calibrate=perf_counter() - a)
        for mode, charges in (("width", width), ("calibrated", cost)):
            r = experiment((masks, work, charges), name, mode, times)
            result.append(dict(name=name, mode=mode, **r))
    # A separate consecutive-seed stress scan, kept apart from the
    # initially held-out batches. Retain the entire block including ties.
    for seed in range(190000, 190010):
        name = f"stress{seed}"
        qs = j.perturb(Random(seed))
        start = perf_counter()
        masks, work, _ = j.t.compile_batch(g, roots, qs)
        a = perf_counter()
        cost, _ = j.e.charge(g, [dict(zip(j.ascii_lowercase, q)) for q in qs], cal)
        times[name] = dict(acquire=a - start, calibrate=perf_counter() - a)
        r = experiment((masks, work, cost), name, "calibrated", times)
        result.append(dict(name=name, mode="calibrated", **r))
    return result
