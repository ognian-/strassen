"""Private run changes on the original radius books and raw sensor tariffs."""

import itertools
from collections import Counter
from fractions import Fraction as Q
from random import Random

from ..fiftyfour._centertariff import books, devices
from ..fiftyfour.common import past
from ..liv_pilot import shells


def components(row):
    # Connect possible centres with a common destination.
    active = {x for x, t in enumerate(row) if t}
    L = []
    while active:
        S = {min(active)}
        active -= S
        while True:
            targets = set().union(*(row[x] for x in S))
            more = {x for x in active if targets.intersection(row[x])}
            if not more:
                break
            S |= more
            active -= more
        L.append([sum(1 << s for s in S), sum(len(row[x]) for x in S)])
    return L


def visibility(board, masks):
    C = [components(row) for row in board]
    local = [
        sum(1 << x for x, t in enumerate(row) if y in t)
        for row in board
        for y in range(1, 33)
    ]
    glob = Counter()
    private = Counter()
    best = (-1, None)
    for v in masks:
        c = sum(k for cc in C for m, k in cc if not (v & m and ~v & m))
        b = sum(m.bit_count() for m in local if not (v & m and ~v & m))
        assert c <= b
        glob[c] += 1
        private[b] += 1
        best = max(best, (b, v))
    assert glob == {0: 20356}
    return {
        "components": C,
        "closed": sorted(glob.items()),
        "clairvoyant": sorted(private.items()),
        "best": best,
    }


def route(board, t, device, T, policy, loss):
    # One shared bit. The private rule never inspects the preceding centre.
    mask, bits, reads, gates, lookup, writes = device
    f = T["encoder"]
    keep = None
    acquired = hits = stores = bits_out = compare = old_reads = attempts = changes = 0
    for j, (x, y, r) in enumerate(t):
        has = keep is not None
        fail = bool(loss == "hint" and j == 0)
        if policy == "public" and has:
            hits += 1
            old_reads += 1
            h = keep
        else:
            acquired += 1
            h = mask >> x & 1
            if policy == "private" and has:
                old_reads += 1
                compare += 1
                changed = h != keep
                changes += int(changed)
                if changed:
                    keep = h
                    stores += 1
                    attempts += 1
                else:
                    hits += 1
                assert h == keep
            else:
                attempts += 1
            if fail:
                bits_out += 5
                assert int(format(y, "05b"), 2) == y
                continue
        assert h == mask >> x & 1
        val = f[r][h][y]
        width = T["width"][r]
        assert 0 <= val < 1 << width and [
            i - 1 for i in board[r][x] if f[r][h][i - 1] == val
        ] == [y]
        bits_out += width
        if policy == "public":
            next_ok = j + 1 < len(t) and t[j + 1][0] == x
            stores += int(next_ok and not has)
            keep = h if next_ok else None
        elif policy == "private" and not has:
            stores += 1
            keep = h
    setup = T["setup_bits"] + bits + int(policy != "plain")
    cold = T["row_writes"] + writes
    probes = acquired * reads + int(loss == "raw")
    service = (
        probes
        + acquired * (gates + lookup)
        + 2 * (len(t) - int(loss == "hint"))
        + compare
        + old_reads
        + stores
    )
    shared = Q(setup + bits_out) + Q(cold + service, 32)
    prefix = shared + acquired
    event = shared + attempts
    if policy == "private":
        assert attempts == changes + 1 + int(loss == "hint")
        assert hits + changes == compare == old_reads
        assert stores == changes + 1 and acquired == len(t)
    return {
        "acquisitions": acquired,
        "reuse": hits,
        "raw": probes,
        "reads": old_reads,
        "checks": compare,
        "changes": changes,
        "writes": stores,
        "attempts": attempts,
        "sent": bits_out,
        "setup": setup,
        "cold": cold,
        "service": service,
        "shared": str(shared),
        "prefix": str(prefix),
        "pulse": str(event),
        "poll": str(event + Q(compare, 32)),
    }


def replay(board, t, menu, assets, loss):
    out = {}
    for policy in ("plain", "public", "private"):
        prices = {
            tag: route(board, t, r, assets[r[0]], policy, loss)
            for tag, r in menu.items()
        }
        out[policy] = prices
    benchmark = min(Q(r["prefix"]) for r in out["plain"].values())
    for r in out["private"].values():
        r["cross"] = str((benchmark - Q(r["pulse"])) / r["checks"])
    return out


def run(times, inputs):
    panel = past(54, "centerprice")
    board = shells.panel(False)
    calls = [
        (x, y - 1, r) for r, R in enumerate(board) for x, S in enumerate(R) for y in S
    ]
    traces = [sorted(calls), sorted(calls, key=lambda z: (z[1], z[0])), calls[:]]
    Random(55701).shuffle(traces[-1])
    runs = [1 + sum(a[0] != b[0] for a, b in itertools.pairwise(t)) for t in traces]
    assert len(calls) == 992 and all(sorted(t) == traces[0] for t in traces)
    assert all(board[0])
    out = {
        "runs": runs,
        "columns": visibility(board, [v[0] for v in panel["profiles"]]),
    }
    for mode in ("reliable", "transient"):
        devices1 = devices(mode == "transient")
        assets = {r[0]: books(board, r[0]) for r in devices1.values()}
        data = {
            loss: [replay(board, t, devices1, assets, loss) for t in traces]
            for loss in ("none", "hint", "raw")
            if loss != "raw" or mode == "reliable"
        }
        for row in panel["cases"][mode]["sweeps"]:
            tag, j, cache, fail, *prior = row
            if tag not in devices1:
                continue
            R = data["hint" if fail else "none"][j]["public" if cache else "plain"][tag]
            assert prior == [
                R["acquisitions"],
                R["reuse"],
                R["writes"],
                992 - fail,
                R["sent"],
                R["service"],
                R["setup"],
                R["cold"],
                R["shared"],
                R["prefix"],
            ]
        out[mode] = data
    return out
