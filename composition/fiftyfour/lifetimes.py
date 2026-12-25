"""Cold and reusable deployments with explicitly paid twelve-call forecasts."""

from collections import defaultdict

from ..fortyseven.common import get


def sums(B):
    return sum(x[0] for x in B), sum(x[1] for x in B)


def panel(T, build):
    n = T[0][0]
    P = len(T)
    kind = T[0][3]
    assert n * P == 288
    by_worker = []
    history = None
    pilot = rolling = 0
    rolling_reads = 0
    last = None
    for _, start, _, k, b, fee, begin, end, wall, data in T:
        assert k == kind
        prep, load, compare, forecast, prev, B, worker = data
        assert prev == last
        assert wall >= worker >= prep + load + compare
        x, y = sums(B[:12])
        a, d = sums(B)
        full = fee + load
        calc = (x - y) * (n // 12) - full
        held = n * (a - x - d + y) - (n - 12) * full
        assert calc == forecast and n * a >= held
        by_worker.append(
            [
                start,
                a,
                d + full,
                forecast,
                held,
                a - d - full,
                prev,
                fee,
                load,
                prep,
                compare,
                wall - worker,
                wall,
                sum(t[2] for t in B),
                sum(t[3] for t in B),
            ]
        )
        last = calc + (fee if kind != "cold" else 0)
        # Both sets of 12 are already paid. Use the sign of the running
        # saving for the remaining calls. All builds and loads are sunk.
        pilot += full + (x + d if x > y else y + a)
        if history is None or history > 0:
            rolling += full + (x + d if x > y else y + a)
            rolling_reads += 1
            history = last
        else:
            rolling += a
    # Fixed after the first pilot. A reusable build is paid exactly once.
    first = T[0][-1]
    K = T[0][5] + first[1]
    x, y = sums(first[5][:12])
    assert K > 0
    charge = sum(r[7] + r[8] for r in by_worker)
    A = sum(r[1] for r in by_worker)
    C = sum(r[2] for r in by_worker)
    F = (x - y) * 24 - P * first[1] - (P if kind == "cold" else 1) * T[0][5]
    held = 288 * ((A - x) - (C - charge - y)) - 276 * charge
    first_paid = x + C if F > 0 else K + y + A
    # In a deployable forecast the next cold build has not yet been
    # purchased. Predict its fee from the first measurement.
    future = (x - y) * 23 - (P - 1) * (first[1] + (T[0][5] if kind == "cold" else 0))
    sunk = x + C if future > 0 else K + y + A
    # Compare process decisions on held-out calls. Incremental worker
    # fees differ for the first process of a reuse series.
    diag = [
        sum((r[3] > 0) == (r[4] > 0) for r in by_worker),
        sum((r[3] > 0) == (r[5] > 0) for r in by_worker),
        sum((r[6] > 0) == (r[5] > 0) for r in by_worker[1:]),
        P - 1,
    ]
    return [
        [n, kind],
        by_worker,
        [
            A,
            C,
            charge,
            F,
            held,
            first_paid,
            pilot,
            rolling,
            rolling_reads,
            sunk,
            build[T[0][4]][2],
        ],
        diag,
    ]


def run(times, inputs):
    S = get("restarts", inputs)
    G = defaultdict(list)
    for r in S["workers"]:
        G[r[0], r[3]].append(r)
    rows = [panel(T, S["build"]) for _, T in sorted(G.items())]
    B = S["build"]
    a, b = B[0][0], S["workers"][-1][7]
    duration = b[0] - a[0]
    assert sum(r[2] for r in B) + sum(r[8] for r in S["workers"]) <= duration
    return {
        "series": rows,
        "build": [min(r[2] for r in B), max(r[2] for r in B), sum(r[2] for r in B)],
        "host": [
            duration,
            b[1] - a[1],
            b[2] - a[2],
            min(r[6][3] for r in S["workers"]),
            max(r[6][3] for r in S["workers"]),
        ],
    }
