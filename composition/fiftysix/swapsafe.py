"""Worst-prefix hidden-write bills for all fault placements, checks and final copies."""

from collections import Counter
from functools import cache
from itertools import product

from ..fiftyfive._guard import BLOCKS, local, rates, resolve, winners
from ..fortyseven.common import get, past
from .swaptwo import state, twice

REQUIRES = ("swapstreams",)
METHODS = ("ideal", "zero", "two", "ack")
BUDGETS = (0, 3, 8, 16, 48)
LOCK = dict(zip(METHODS, (2, 2, 3, 4), strict=True))


@cache
def buy(V, scan, method):
    return (twice if method == "two" else local)(V, scan)


@cache
def serve(V, pair):
    if not pair:
        return 0, BLOCKS
    W, scan, refund = resolve((2, pair), V)
    assert W == winners(V)
    return refund, tuple(scan)


def branches(V, w, method, pair, A, q):
    # The fee is known before choosing to validate. No debit amount or
    # address is available to the choice. A released balance is public.
    if not pair:
        yield A, BLOCKS, [0, 0, 0, 0, 0, 0]
        return
    lock = LOCK[method]
    ask = A >= lock + q
    for miss in range(1 + int(w > 0 and method in ("zero", "two"))):
        attempted, valid = state(w, method, miss)
        assert attempted <= lock <= A
        saved, scan = serve(V, pair if ask and valid else None)
        assert saved <= 7
        B = A - attempted - q * int(ask) + saved
        assert B >= 0
        yield (
            B,
            scan,
            [
                attempted,
                q * int(ask),
                saved,
                int(bool(saved and w)),
                int(ask and not saved),
                int(not ask),
            ],
        )


def play(tape, method, opening, changing):
    # A state determines the exact cumulative bill via the reserve equation.
    # Keep both the worst and the all-reliable trajectories.
    states = {(opening, None)}
    actual = (opening, None)
    log = []
    total = [0] * 7
    for k, (w, V) in enumerate(tape):
        p, q = rates(k, changing)
        nxt = set()
        actual2 = None
        for A, pair in states:
            for j, (B, scan, fields) in enumerate(branches(V, w, method, pair, A, q)):
                option = buy(V, scan, method) if B >= p + LOCK[method] else None
                copy = p if option else 0
                next_state = (B - copy, option)
                nxt.add(next_state)
                if (A, pair) == actual and not j:
                    actual2 = next_state
                    for i, x in enumerate([copy, *fields]):
                        total[i] += x
        assert actual2 in nxt
        actual = actual2
        states = nxt
        lo = min(v for v, t in states)
        assert lo >= 0
        log.append(opening - lo)
    assert opening - actual[0] == sum(total[:3]) - total[3]
    return log, total


def batch(entry, detail):
    program, _, events, orders, ids = entry
    events = [(len(w), bytes.fromhex(v)) for w, v in events]
    tapes = [[events[k] for k in q] for q in orders]
    groups = Counter(ids)
    assert len(ids) == 144 and all(len(t) == 121 for t in tapes)
    records = []
    for A, changing, method in product(BUDGETS, (False, True), METHODS):
        costs = [0] * 7
        peaks = [0] * 121
        upper = -(10**9)
        for j, tape in enumerate(tapes):
            logs, total = play(tape, method, A, changing)
            upper = max(upper, max(logs))
            assert upper <= A
            for i, v in enumerate(logs):
                peaks[i] += v * groups[j]
            for i, v in enumerate(total):
                costs[i] += v * groups[j]
        records.append(
            [
                A,
                int(changing),
                method,
                upper,
                peaks[-1],
                max(peaks),
                costs,
                peaks if detail and A == 48 else None,
            ]
        )
    return [program, len(tapes), records]


def run(times, inputs):
    result = []
    for plan in [
        past(54, "steertapes")["series"],
        past(55, "guardstreams"),
        get("swapstreams", inputs),
    ]:
        result.append([batch(e, len(result) == 2) for e in plan])
    return {
        "columns": [
            "copy",
            "tracker",
            "validity",
            "saved",
            "edited_success",
            "paid_failure",
            "expired",
        ],
        "series": result,
    }
