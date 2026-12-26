"""A second family of partial observations for one unit of edit slack."""

from collections import Counter

import numpy as np

from ..fiftythree import tradeoff as prior
from .common import old

# Four images per replacement, flattened in row order. First r rows/columns.
SMALL = (
    (2, 2, (0, 2, 2, 0, 0, 1, 1, 0)),
    (4, 3, (3, 12, 0, 3, 4, 0, 9, 3, 7, 15, 10, 0, 4, 12, 7, 11)),
    (4, 3, (13, 6, 11, 5, 7, 12, 14, 8, 14, 10, 7, 1, 9, 6, 9, 1)),
    (5, 2, (8, 0, 30, 4, 30, 0, 8, 30, 12, 2, 6, 31, 15, 5, 6, 0, 8, 25, 8, 25)),
)
WEIGHTS = (2, 1, 1, 2, 3, 1)


def maps():
    K, _, J, _ = prior.maps()
    tests = [K, J]
    for n, r, rows in SMALL:
        P = np.eye(n, dtype=int)[:r]
        tests.append((prior.bits(n, *rows).reshape(4, n, n), P, P.T))
    return tests


def charges():
    small = prior.reductions()
    # Removing any block with five incident changes already gives a
    # contradiction. Check the smaller degrees without the cap at six.
    rows = []
    for t, u, mask, budget, weight in small["charges"]:
        v = mask.bit_count()
        if max(t, u) > 4 or v == 4:
            continue
        if weight <= 3 * budget:
            assert not v or min(t, u) == v
            if weight < 3 * budget:
                assert sorted([t, u]) == [1, 3] and v == 1
            rows.append([t, u, mask, budget, weight])
    assert len(small["double_supplies"]) == 8
    return rows


def representatives(n, path, loss, threshold):
    """Prune cycles by the weakest consecutive pair, then reduce by symmetry."""

    def extend(v):
        if len(v) == n:
            if path or loss[v[-1], v[0]] >= threshold:
                yield v
            return
        for e in range(16):
            if path or not v or loss[v[-1], e] >= threshold:
                yield from extend((*v, e))

    C = Counter()
    for v in extend(()):
        images = []
        for reflect, g in prior.orientations():
            w = tuple(prior.orient(v, reflect, g))
            for j in range(1 if path else n):
                images.append(w[j:] + w[:j])
        C[min(images)] += 1
    if not path:
        adjacent = (loss >= threshold).astype(int)
        assert C.total() == np.trace(np.linalg.matrix_power(adjacent, n))
    else:
        assert C.total() == 16**n
    return sorted(C.items())


def sums(tests, v, path):
    return [
        sum(prior.core(t, prior.orient(v, r, g), path) for r, g in prior.orientations())
        for t in tests
    ]


def shortlist():
    """All nontrivial components still possible on the first weighting."""
    tests = prior.maps()
    cycles = prior.cycles(tests)
    assert cycles["cycle_loss"] == old("tradeoff")["cycles"]["cycle_loss"]
    loss = np.array(cycles["cycle_loss"])
    spare = 8 * 72 - cycles["path_loss"]
    assert spare == 132 and int(loss.max()) == 576
    allowed = 8 * 36
    table = []
    live = []
    for path in (False, True):
        for n in range(1, 20):
            threshold = spare * n - allowed
            if threshold > (0 if path else int(loss.max())):
                break
            cases = []
            for v, count in representatives(n, path, loss, threshold):
                # Correct fixed points use substitution separately.
                if n == 1 and not path and v[0] % 5 == 0:
                    continue
                costs = sums(tests, v, path)
                extra = sum(
                    a * b for a, b in zip(prior.WEIGHTS, costs, strict=True)
                ) - 8 * (288 * n + 360 * path)
                assert extra > 0
                cases.append([v, count, costs, extra])
                if extra <= allowed:
                    live.append((v, path, extra))
            table.append(
                {"arcs": n, "path": path, "threshold": threshold, "cases": cases}
            )
        assert n == (3 if path else 7)
    assert live == [((3,), False, 8), ((3, 3), False, 224), ((3,), True, 216)]
    return {
        "max_pair": int(loss.max()),
        "per_arc": spare,
        "allowed": allowed,
        "screen": table,
        "remaining": live,
    }


def weights(tests):
    raw = [prior.panel(t)[:20] for t in tests]
    readings = []
    for row in raw:
        costs = []
        for s in range(1, 16):
            costs.append(
                sum(
                    row[sum(((s >> i) & 1) << g[i] for i in range(4)) - 1]
                    for _, g in prior.orientations()
                )
            )
        costs.extend([8 * row[15], 2 * sum(row[16:20])])
        readings.append(costs)
    for v, path in [((3,), False), ((3,), True), ((3, 3), False)]:
        for costs, t in zip(readings, sums(tests, v, path), strict=True):
            costs.append(t)
    weighted = (np.array(WEIGHTS) @ readings).tolist()
    assert weighted == [232] * 15 + [792, 136, 644, 1492, 1340]
    P, I, L, O, H, C = weighted[14:]
    G = L + 2 * P
    assert I + G == 6 * P
    extras = [O - G, H - G - I, C - 2 * G]
    allowance = [P - 2 * (I - 3 * P), I - 3 * P]
    assert extras == [44, 100, 140] and allowance == [40, 96]
    return {
        "images": SMALL,
        "weights": WEIGHTS,
        "raw": raw,
        "eightfold": readings,
        "total": weighted,
        "extra": extras,
        "allowance": allowance,
    }


def run(times, inputs):
    return {"charges": charges(), "first": shortlist(), "second": weights(maps())}
