"""Propagate whole-tree tests on vertex sets before allocating circuit gates."""

import json
import os
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from ..thirtytwo.larch import P, load, read


def build(g, early=False, track=None, threshold=32, measure=None):
    from b15_suffix import experiment

    circuit = experiment.Circuit()
    parents = defaultdict(list)
    for v, slots in g.slots.items():
        parents[0 if v == g.root else g.cover[v], tuple(slots)].append(v)
    order = sorted(parents, key=lambda k: k[0] or g.cover[g.root] + 1)

    def allowed(owners, x, accepted):
        return frozenset(v for v in owners if not accepted.isdisjoint(g.slots[v][x]))

    # Boolean pass. Store just feasible owner sets, no multiplicities,
    # Cartesian transition lists, prefix histories, or arithmetic.
    # A sole parent never distinguishes possible owners at a sibling.
    # All slots in the replayed graphs have a productive witness.
    demand = set()
    for m, parts in reversed(order):
        if m in demand or len(parents[m, parts]) > 1:
            demand.update(parts)

    def basis(values):
        answer = set()
        for v in sorted(values, key=len):
            if v != frozenset().union(*(t for t in answer if t < v)):
                answer.add(v)
        return answer

    possible = defaultdict(set)
    peak = 0
    for m, parts in order:
        owners = parents[m, parts]
        if m not in demand:
            continue
        rows = {frozenset(owners)}
        for x in parts:
            col = {allowed(owners, x, y) for y in possible[x]}
            rows = {v & t for v in rows for t in col if not v.isdisjoint(t)}
            peak = max(peak, len(rows))
        possible[m].update(rows)
    tests = defaultdict(set)
    tests[0].add(frozenset([g.root]))
    for m, parts in reversed(order):
        if not parts:
            continue
        owners = parents[m, parts]
        tests[m] = basis(tests[m])
        cols = [
            {allowed(owners, x, y) for y in possible[x]}
            if x in demand
            else {frozenset(owners)}
            for x in parts
        ]
        for j, x in enumerate(parts):
            rows = {v.intersection(owners) for v in tests[m]}
            for i, col in enumerate(cols):
                if i != j:
                    rows = {v & t for v in rows for t in col if not v.isdisjoint(t)}
            tests[x].update(
                frozenset(c for v in row for c in g.slots[v][x]) for row in rows if row
            )
    for m in tests:
        tests[m] = basis(tests[m])
    raw = sum(map(len, possible.values()))
    del possible
    states = defaultdict(dict)

    def combine(store, accepted, gate, probes):
        code = frozenset(t for t in probes if not t.isdisjoint(accepted))
        assert code
        rep, old = store.get(code, (accepted, None))
        store[code] = (rep, circuit.accumulate(old, gate))

    selected = 0
    width = predicted = 0
    for m, parts in order:
        owners = parents[m, parts]
        shape = []
        # At most 2^owners distinct masks. Require a strict
        # pigeonhole reduction on at least one child before a prepass.
        gate_first = (
            early
            and early not in (3, 4, 5, 6)
            and (early != 2 or any(len(states[x]) >= (1 << len(owners)) for x in parts))
        )
        selected += int(bool(gate_first))
        if gate_first:
            # Compute only owner masks. Test the suffix basis before
            # allocating a child column or a product gate.
            saved = []
            for x in parts:
                groups = defaultdict(list)
                for y, gate in states[x].values():
                    a = allowed(owners, x, y)
                    if a:
                        groups[a].append(gate)
                shape.append(groups.keys())
                saved.append(groups)
            checks = [tests[m]]
            for masks in reversed(shape[1:]):
                checks.append(
                    basis(
                        {
                            v & t
                            for v in checks[-1]
                            for t in masks
                            if not v.isdisjoint(t)
                        }
                    )
                )
            viable = {frozenset(owners)}
            for masks, probes0 in zip(shape, reversed(checks)):
                reps = {}
                for v in viable:
                    for mask in masks:
                        if v & mask:
                            z = v & mask
                            reps[
                                frozenset(t for t in probes0 if not t.isdisjoint(z))
                            ] = z
                predicted = max(predicted, len(reps))
                viable = set(reps.values())
        if gate_first:
            probes = checks

            def stream():
                for masks in saved:
                    col = {}
                    for a, gates in masks.items():
                        for gate in gates:
                            col[a] = circuit.accumulate(col.get(a), gate)
                    yield col

            columns = stream()
        elif early in (3, 4, 5, 6):
            # Backward suffix supports only, then emit one gate column.
            probes = [tests[m]]
            for x in reversed(parts[1:]):
                masks = {allowed(owners, x, y) for y, _ in states[x].values()}
                probes.append(
                    basis(
                        {
                            v & t
                            for v in probes[-1]
                            for t in masks
                            if not v.isdisjoint(t)
                        }
                    )
                )

            def emit():
                for x in parts:
                    col = {}
                    for y, gate in states[x].values():
                        a = allowed(owners, x, y)
                        if a:
                            col[a] = circuit.accumulate(col.get(a), gate)
                    yield col

            columns = emit()
        else:
            columns = []
            for x in parts:
                col = {}
                for y, gate in states[x].values():
                    a = allowed(owners, x, y)
                    if a:
                        col[a] = circuit.accumulate(col.get(a), gate)
                columns.append(col)
            probes = [tests[m]]
            for col in reversed(columns[1:]):
                probes.append(
                    {v & t for v in probes[-1] for t in col if not v.isdisjoint(t)}
                )
        rows = [(frozenset(owners), None)]

        def batched():
            while probes:
                # A pair of successive checks shares a batch.
                batch = [probes.pop() for _ in range(min(2, len(probes)))]
                yield from batch

        if track is not None:
            import sys

            track.append(
                [
                    len(parts),
                    len(probes),
                    sum(map(len, probes)),
                    sum(sys.getsizeof(g) + sum(map(sys.getsizeof, g)) for g in probes),
                    0,
                ]
            )
        if measure is not None:
            measure(probes)
        suffix = (
            batched()
            if early == 5 or early == 6 and len(probes) >= threshold
            else (
                (probes.pop() for _ in range(len(probes)))
                if early in (4, 6)
                else reversed(probes)
            )
        )
        for col, check in zip(columns, suffix):
            block = {}
            for v, gate in rows:
                for t, q in col.items():
                    if v & t:
                        combine(block, v & t, circuit.accumulate(gate, q, True), check)
            rows = block.values()
            width = max(width, len(block))
            if track is not None:
                track[-1][-1] = max(track[-1][-1], len(block))
        for v, gate in rows:
            combine(states[m], v, gate if parts else 0, tests[m])
    full = g.cover[g.root]
    circuit.mark = [
        (m, q)
        for m, d in states.items()
        if m and m != full and m.bit_count() > 1
        for _, q in d.values()
    ]
    ((_, root),) = states[0].values()
    if early == 1:
        assert predicted == width
    return circuit.evaluate(root), dict(
        raw=raw,
        boolean_peak=peak,
        probes=sum(map(len, tests.values())),
        states=sum(map(len, states.values())) - 1,
        gates=len(circuit.ops),
        width=width,
        **(dict(selected=selected) if early == 2 else {}),
    )


def run(times, inputs, early=False):
    load()
    from random import Random

    from b15_suffix import count, experiment, graph, truth_table
    from b15_suffix_context import panels

    path = Path(os.environ.get("LARCH_DATA", Path.home() / "matsen/larch/data"))
    refs = {
        r["case"]: r for r in read(P / "publication/A15-B15/b15-suffix-context.tsv")
    }
    pins = json.loads((count.ORACLES / "counts.json").read_text())
    out = {}
    for name, g in panels(path):
        from ..thirtytwo.display import build as prior
        import tracemalloc
        import time
        import gc

        def measure(fn):
            gc.collect()
            tracemalloc.start()
            start = time.perf_counter()
            values = fn(g)
            times.setdefault(name, []).append(
                [time.perf_counter() - start, tracemalloc.get_traced_memory()[1]]
            )
            if early == 6:
                blocks = sum(
                    q.count for q in tracemalloc.take_snapshot().statistics("filename")
                )
                times[name][-1].extend([blocks, tracemalloc.get_traced_memory()[0]])
            tracemalloc.stop()
            return values

        if early in (5, 6):
            trace = []
            actual, log = build(g, 4, trace)
            order = [4, 5, 5, 4] if early == 5 else [6, 4, 4, 6]
            for v in order:
                fresh, stats0 = measure(lambda graph: build(graph, v))
                assert (fresh, stats0) == (actual, log)
            log["order"] = order
            log["layers"] = trace
        elif early == 4:
            order = [3, 0, 4, 4, 0, 3]
            trials = [measure(lambda graph: build(graph, variant)) for variant in order]
            actual, log = trials[1]
            assert all(v == actual and stats == log for v, stats in trials)
            log["order"] = order
        else:
            actual, log = measure(build)
        if early and early not in (4, 5, 6):
            fresh, stats0 = measure(lambda graph: build(graph, early))
            assert fresh == actual
            log["measured"] = stats0
        ctrl, _ = measure(prior)
        expected, stats = measure(truth_table)
        assert actual == ctrl
        assert expected == actual
        total, support = actual
        digest = None
        if name in pins:
            assert total == pins[name]["distinct_topologies"]
            _, raw = experiment.routes(g)
            _, fold = experiment.routes(experiment.fold(g))
            table = "".join(
                f"{m:x}\t{support[m]}\t{raw[m]}\t{fold[m]}\n" for m in sorted(support)
            )
            digest = sha256(table.encode()).hexdigest()
            assert digest == pins[name]["support_rows_sha256"]
        assert log["states"] == int(refs[name]["new_states"])
        out[name] = dict(
            **log,
            old=stats["states"],
            prior_gates=stats["gates"],
            support=len(support),
            total=total,
            digest=digest,
        )
    rng = Random(320032)
    for i in range(96):
        n = rng.randint(2, 5)
        g = graph(
            *count.boxes(
                [
                    [rng.sample(range(5), rng.randint(1, 4)) for _ in range(n)]
                    for _ in range(rng.randint(3, 8))
                ]
            )
        )
        assert build(g, early)[0] == truth_table(g)[0]
    return dict(panels=out, controls=i + 1)
