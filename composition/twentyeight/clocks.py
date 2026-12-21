"""What the zero-mark boundary does to each punctured product table."""

import json
from collections import Counter
from itertools import combinations
from time import perf_counter

from ..twentyfive.clocks import discrim
from ..twentyseven import clocks as prev
from .common import XXV, get


def binary_bank(labels, e, thin, zero=0):
    assert e >= 0 and thin in labels
    return [
        (t, g)
        for t in labels
        for g in (0, 1)
        for _ in range(e + 1 - int((t, g) == (thin, zero)))
    ]


def binary_evidence(obs):
    ranks = []
    for n in [3, 4]:
        for labels in combinations(range(7), n):
            v = [
                [obs[j][i] for j in (0, 1, 4)] + [[prev.S, prev.S]] * (n - 3)
                for i in labels
            ]
            q = prev.det(v)
            assert q[0] * q[1] > 0
            ranks.append([labels, q])
    designs = []
    for labels in combinations(range(7), 5):
        for thin in labels:
            for g in (0, 1):
                q = binary_bank(labels, 1, thin, g)
                counts = Counter()
                assert len(q) == 19
                for a, b in combinations(range(len(q)), 2):
                    kept = {r for j, r in enumerate(q) if j != a and j != b}
                    paired = sum((t, 1) in kept and (t, 0) in kept for t in labels)
                    assert len({t for t, h in kept}) == 5 and paired >= 4
                    counts[paired] += 1
                designs.append([labels, thin, g, counts[4], counts[5]])
    return dict(minors=ranks, designs=designs)


def run(times, inputs):
    started = perf_counter()
    report = prev.run({}, inputs)
    assert json.loads(json.dumps(report)) == get("clocks")
    times["punctures"] = perf_counter() - started
    started = perf_counter()
    base = get("clocks", XXV)
    assert base["bits"] == [1, 1, 0, 0, 1, 1]
    obs = base["observations"]
    assert obs[0] == obs[2] and obs[1] == obs[3]
    assert all(obs[j][0][0] <= base["scale"] <= obs[j][0][1] for j in range(6))
    # With a third independent zero-mark ray, the binary residual
    # at x=0 is already split. The same holds in a neighbourhood.
    bounds = {}
    for ids, q, *_ in base["compressed"]["five"]:
        d, e, f = q[3:]
        delta = discrim(d, e, f)
        assert delta[0] > 0 and d[0] * d[1] > 0
        bounds[tuple(ids)] = [d, delta]
    assert len(bounds) == 21
    summary = {}
    for key, menus in report["panels"].items():
        tally = Counter()
        for menu in menus:
            channels = menu["channels"]
            for pair, rank, slack, proof in menu["proofs"]:
                labels = {t for j, (t, g) in enumerate(channels) if j not in pair}
                if key.startswith("four"):
                    labels.add(0)
                assert slack > 0 and len(proof) == rank
                if rank == 10:
                    assert len(labels) >= 6
                    tally["linear"] += 1
                else:
                    assert rank == 9 and tuple(sorted(labels)) in bounds
                    tally["nine"] += 1
                    # The time-zero row is free for normalized factors.
                    if 0 in labels:
                        tally["zero"] += 1
                    else:
                        ids = sorted(labels | {0})
                        assert len(ids) == 6
                        tally["added_normalization"] += 1
        summary[key] = [
            tally[k] for k in ["linear", "nine", "zero", "added_normalization"]
        ]
    # The normalized double repetition fails after erasing both
    # marked readings at a positive time, with only 3 mixed rows left.
    repeated = [(j, g) for j in range(1, 5) for g in (0, 0, 1, 1)]
    missed = []
    for i in range(1, 5):
        cut = [k for k, u in enumerate(repeated) if u == (i, 1)]
        rows = sorted({t for k, (t, g) in enumerate(repeated) if k not in cut and g})
        assert len(rows) == 3
        missed.append([cut, rows])
    # Follow-up. On any four positive time labels, erasing an
    # entire ordinary reading can also produce a positive ambiguity.
    # Check every repeated design by its distinct rows.
    full = []
    for labels in combinations(range(1, 7), 4):
        rows = [(i, g) for i in labels for g in (0, 1)]
        test = [prev.quadratic(base, row) for row in rows + [(0, 0)]]
        proof = prev.certificate(test + [test[0]])  # square padding by a duplicate
        assert proof[0] == 9 and proof[1] > 0
        triples = []
        for i in labels:
            v = [[obs[j][k] for j in (0, 1, 4)] for k in labels if k != i]
            gap = prev.det(v)
            assert gap[0] * gap[1] > 0
            triples.append(gap)
        channels = [row for row in rows for _ in range(2)]
        marks = []
        for a, b in combinations(range(16), 2):
            kept = {r for j, r in enumerate(channels) if j != a and j != b}
            rank = len(kept) + 1
            if rank == 8:
                assert channels[a] == channels[b]
                marks.append([a, b, *channels[a]])
            else:
                assert rank == 9
        assert len(marks) == 8
        full.append([labels, proof, triples, marks])
    assert len(base["compressed"]["six"]) == len(list(combinations(range(7), 6)))
    binary = binary_evidence(obs)
    times["boundary"] = perf_counter() - started
    return dict(
        minimum=report["minimum"],
        linear=report["linear"],
        summary=summary,
        face=[2, 3],
        ternary=[[ids, *values] for ids, values in bounds.items()],
        lost_mixed=missed,
        double=full,
        binary=binary,
        legacy=report["summary"],
    )
