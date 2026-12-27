"""Short streams, exact checkpoint equivalence and sharp restart prices."""

from collections import Counter, defaultdict
from functools import cache
from itertools import product
from math import comb, fsum, log2
from time import perf_counter

from ._files import source
from ._motion import MODELS, VALUES, actions, histories, table
from ._motioncodec import library, optimize, read, trial_access, write
from ._prioritysets import build


def refine(t):
    """Last prediction and update behaviour over all named continuations."""
    classes = [0] * t.size
    rounds = []
    while True:
        labels = [
            (
                t.pred[s],
                tuple(
                    classes[t.advance(s, j, o)]
                    for j in range(1, 10)
                    for o in range(t.orientations)
                ),
            )
            for s in range(t.size)
        ]
        after = [labels.index(z) for z in labels]
        rounds.append(len(set(after)))
        if after == classes:
            break
        classes = after
    self_predictions = [state for state, q in zip(t.states, t.pred) if state[0] == q]
    return {
        "size": t.size,
        "horizons": rounds,
        "classes": classes,
        "self": self_predictions,
    }


def delta(lib):
    tab = table("delta")
    predecessors = []
    for (j, d), q in zip(tab.states, tab.pred):
        if j == q:
            p = j - d
            predecessors.append(
                [j, p, 2 * abs(VALUES[p - 1] - VALUES[j - 1]).bit_length()]
            )
    x = bytes([17])
    costs = [0] * tab.size
    columns = []
    for _ in range(5):
        costs = [
            min(b + costs[u] for b, r, j, o, u in actions(tab, s, x, 0, 1, 1, 0))
            for s in range(tab.size)
        ]
        columns.append(costs)
    assert costs[0] == 29 and costs[tab.states.index((7, 4))] == 15
    files = {}
    for d in (64, 256):
        data = bytes([5]) + x * (2 * d - 1)
        files[d] = []
        for policy in (0, 1, 2):
            n, bits, path = optimize(lib, data, tab, 1, d, policy)
            msg, ledger, _ = write(data, tab, 1, d, policy, path)
            assert len(msg) == n and read(msg) == data
            replay = trial_access(lib, tab, msg, data, (d - 1, d, d + 1))
            files[d].append([n, bits, ledger, replay])
        assert files[d][0][0] + 1 == files[d][1][0]
    return {
        "predecessor_extra": sorted(predecessors),
        "prices": columns,
        "access": files,
    }


def finite(lib, model, w):
    t = table(model)

    @cache
    def choices(s, data):
        return tuple(actions(t, s, data, 0, len(data), w, 0))

    def local(data, h):
        total = s = 0
        while data:
            value = 10**9
            best = None
            for b, r, j, o, u in choices(s, data):
                if h == 1 or len(data) == r:
                    unit = 840 * b // r
                else:
                    unit = min(
                        840 * (b + c) // (r + k)
                        for c, k, _, _, _ in choices(u, data[r:])
                    )
                if unit < value:
                    value = unit
                    best = b, r, u
            b, r, s = best
            total += b
            data = data[r:]
        return total

    report = {}
    for size in range(1, 5):
        losses = [[0] * 5 for _ in range(2)]
        first = {}
        for x in product((0, 2, 3, 5, 17, 255), repeat=size):
            data = bytes(x)
            n, bits, path = optimize(lib, data, t, w, 0, 0)
            msg, _, _ = write(data, t, w, 0, 0, path)
            assert read(msg) == data and len(msg) == n
            reset = optimize(lib, data, t, w, 0, 2)
            if n < reset[0]:
                first.setdefault("gain", [x, n, reset[0], bits, reset[1]])
            for h in (1, 2):
                v = local(data, h)
                a, b = v - bits, (v + 7) // 8 + 6 - n
                assert a >= 0 and b >= 0
                row = losses[h - 1]
                row[0] += int(a > 0)
                row[1] += int(b > 0)
                row[2] += a
                row[3] += b
                row[4] = max(row[4], a)
                if b:
                    first.setdefault(f"miss{h}", [x, bits, v])
        report[size] = {"tests": 6**size, "loss": losses, "first": first}
    choices.cache_clear()
    return report


def pad(lib):
    data = b"\xff" * 63 + bytes([9, 7])
    t = table("square")
    _, bits, seq = optimize(lib, data, t, 1, 0, 0)
    n, aligned, choices = optimize(lib, data, t, 1, 64, 0)
    raw, _, _ = write(data, t, 1, 64, 0, seq)
    assert (bits, aligned, len(raw), n) == (580, 582, 85, 84)
    tied = []
    for cost, path in histories(data, t, 1, 64, 0, n):
        msg, bill, _ = write(data, t, 1, 64, 0, bytes(j * 4 for _, j, o in path))
        assert len(msg) == cost == n and read(msg) == data
        tied.append([sum(bill[3:-1]), [j for _, j, o in path[-2:]], msg.hex()])
    assert len(tied) == 2
    return {
        "bits_first": [bits, len(raw), [j // 4 for j in seq[-2:]]],
        "bytes_first": [aligned, n, [j // 4 for j in choices[-2:]]],
        "ties": tied,
    }


def run(times, inputs):
    begin = perf_counter()
    tables = {m: refine(table(m)) for m in MODELS}
    assert [m for m, x in tables.items() if x["self"]] == ["delta", "paidline"]
    with build("motion", ("-fPIC", "-shared")) as path:
        lib = library(path)
        times["tables_compile"] = perf_counter() - begin
        return {
            "tables": tables,
            "delta": delta(lib),
            "padding": pad(lib),
            "exploratory": {
                f"{t}.{g}.{v}": {
                    m: calibration(source(t, g, v), m)
                    for m in ("square", "line", "delta")
                }
                for t in (2, 3)
                for g in (10, 11, 12)
                for v in ("original", "shuffle", "euler")
            },
            "short": {
                f"{m}/{w}": finite(lib, m, w)
                for m in ("square", "line")
                for w in (1, 0)
            },
            "loss_key": "bit misses, byte misses, cumulative extra bits, cumulative extra bytes, worst extra bits",
        }


@cache
def expectation(n, a, b):
    # Number in a single cell, row and column margins fixed independently.
    total = comb(n, b)
    return fsum(
        k * log2(k) * comb(a, k) * comb(n - a, b - k) / total
        for k in range(max(2, a + b - n), min(a, b) + 1)
    )


def calibration(data, m):
    """Exploratory null, uniform permutation of outcomes within each context."""
    t = table(m)
    names = [VALUES.index(x) + 1 for x in data if x in VALUES]
    groups = defaultdict(list)
    s = 0
    for i, j in enumerate(names):
        if i >= 2:
            groups[names[i - 2], names[i - 1]].append((t.pred[s], j))
        s = t.advance(s, j)
    observed = []
    expected = []
    count = 0
    for (a, b), rows in groups.items():
        left = Counter(q for q, y in rows)
        right = Counter(y for q, y in rows)
        if len(left) == 1 or len(right) == 1:
            continue
        assert a == b
        n = len(rows)
        count += n
        constant = n * log2(n) - fsum(
            k * log2(k) for k in [*left.values(), *right.values()]
        )
        observed.append(constant + fsum(k * log2(k) for k in Counter(rows).values()))
        expected.append(
            constant
            + fsum(expectation(n, r, c) for r in left.values() for c in right.values())
        )
    return [count, round(1e6 * fsum(observed)), round(1e6 * fsum(expected))]
