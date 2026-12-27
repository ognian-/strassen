"""Reissue, stop, or refresh one pair on every original and fresh physical order."""

from collections import Counter
from itertools import product

from ..fiftyfour._steer import Reader
from ..fortyseven.common import get, past
from ._guard import BLOCKS, N, local, rates, resolve, retain, service

REQUIRES = ("guardstreams",)
FIELDS = (
    "copy",
    "track",
    "quotes",
    "savings",
    "local",
    "fixed",
    "global",
    "valid",
    "afteredit",
    "failed",
    "unread",
    "last",
    "unsafewrong",
    "bill",
)
BALANCES = (0, 3, 8, 16, 48)


def play(L, initial, changing, mode):
    token = None
    balance = initial
    total = peak = 0
    sums = Counter()
    for k, (w, V) in enumerate(L):
        p, q = rates(k, changing)
        a, b, r, W, scan = service(balance, token, q, w, V)
        if token:
            sums["valid"] += int(bool(r))
            sums["afteredit"] += int(bool(r) and w > 0)
            sums["failed"] += int(bool(b) and not r)
            sums["unread"] += int(not b)
            sums["unsafewrong"] += int(resolve(token, V)[0] != W)
        balance += r - a - b
        option = local(V, scan) if mode == "guard" else None
        paid, token = retain(balance, p, mode, W, option)
        balance -= paid
        total += N + a + b - r + paid
        peak = max(peak, total - N * (k + 1))
        assert balance >= 0 and total - N * (k + 1) + balance == initial
        for key, x in zip(FIELDS[:4], (paid, a, b, r), strict=True):
            sums[key] += x
        if token:
            sums["global" if token[0] == 1 else "local"] += 1
            sums["fixed"] += int(token[0] == 2 and token[1][0] > token[1][1])
    sums["last"] = paid
    sums["bill"] = total
    assert total == len(L) * N + sum(sums[k] for k in FIELDS[:3]) - sums["savings"]
    return [sums[k] for k in FIELDS], peak


def interrupted(L, initial):
    # Each interruption is a different restart, on the very next check.
    # No hidden charge supplies a new warm tree after this one-use service.
    base = Reader(8, initial)
    logs = []
    for k, (addr, V) in enumerate(L):
        before = base.live.copy()
        base.serve(addr, V)
        # A cold scan or a block built this check paid every leaf.
        seen = [
            b for b in BLOCKS if b not in base.live or base.live[b] is not before.get(b)
        ]
        p, token = retain(base.reserve, 1, "guard", base.response, local(V, seen))
        partial = base.score + p
        assert partial <= initial
        gross = 0
        edit = fail = stale = 0
        if k + 1 < len(L):
            dirt, current = L[k + 1]
            t, q, r, W, _ = service(base.reserve - p, token, 1, len(dirt), current)
            edit = int(bool(r) and bool(dirt))
            fail = int(bool(q) and not r)
            gross = t + q - r
            if token:
                stale = int(resolve(token, current)[0] != W)
        assert partial + gross <= initial
        logs.append(
            [
                p,
                token[0] if token else 0,
                partial,
                partial + gross,
                edit,
                fail,
                stale,
                p + gross,
            ]
        )
    return logs


def batch(series):
    program, _, events, sequence, mapping = series
    data = [(w, bytes.fromhex(v)) for w, v in events]
    tapes = [[data[k] for k in order] for order in sequence]
    groups = Counter(mapping)
    assert sum(groups.values()) == 144 and all(len(t) == 121 for t in tapes)
    ongoing = []
    for changing, A, mode in product((False, True), BALANCES, ("global", "guard")):
        total = Counter()
        high = 0
        for i, count in groups.items():
            vals, peak = play([(len(w), v) for w, v in tapes[i]], A, changing, mode)
            high = max(high, peak)
            for k, v in enumerate(vals):
                total[k] += v * count
        ongoing.append(
            [int(changing), A, mode, high, [total[k] for k in range(len(FIELDS))]]
        )
    cuts = []
    for A in BALANCES:
        aggregate = [[0] * 6 for _ in range(121)]
        high = 0
        for i, count in groups.items():
            logs = interrupted(tapes[i], A)
            for j, (p, kind, z, u, e, f, y, inc) in enumerate(logs):
                high = max(high, z, u)
                for k, v in enumerate((p, kind == 2, e, f, y, inc)):
                    aggregate[j][k] += count * v
        sums = list(map(sum, zip(*aggregate, strict=True)))
        cuts.append([A, high, sums, aggregate if A == 48 else aggregate[-1]])
    return [program, len(tapes), ongoing, cuts]


def run(times, inputs):
    hist = past(54, "steertapes")["series"]
    new = get("guardstreams", inputs)
    return {
        "columns": FIELDS,
        "old": list(map(batch, hist)),
        "fresh": list(map(batch, new)),
    }
