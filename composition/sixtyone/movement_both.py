"""Simultaneous edits. The saving relative to cold service depends on old headers."""

import json
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from math import comb, prod
from pathlib import Path

from ..sixty import movement_tape as v


def untouched(n):
    rows = sum(comb(n, k) * prod(range(1, 2 * k - 1, 2)) for k in range(1, n + 1))
    splits = sum(comb(n, k) * (2 ** (k - 1) - 1) for k in range(1, n + 1))
    return rows, rows - n, splits


def rewrite(side, W, targets):
    table, old, m = side
    c = Counter()
    c["test_subtree"] = len(table)
    for s in list(table):
        if s & targets:
            c["delete_profile"] += len(table.pop(s))
    c["drop_group"] = len(old) + sum(map(len, old.values()))
    return v.regroup(m, W, table, c), c


def work(W, m):
    current = []
    cold = Counter()
    for z in [m, m ^ 2047]:
        tab = {}
        current.append((tab, v.regroup(z, W, tab, cold), z))
    R, P = [x[1] for x in current]
    oldheaders = len(R) + len(P)
    probeheaders = len(P)
    prev, old, _, _ = v.serve(R, P, {}, cold)
    probe = ~m & 2047
    k = (probe & -probe).bit_length() - 1
    words = W.copy()
    for j, c in ((0, 0), (k, 1)):
        words[j] = words[j][:c] + str(3 - int(words[j][c])) + words[j][c + 1 :]
    R, u = rewrite(current[0], words, 1)
    P, w = rewrite(current[1], words, 1 << k)
    u += w
    nxt, minima, winning, checksum = v.serve(R, P, prev, u)
    assert all(abs(cost - old[j]) <= 2 for j, cost in minima.items())
    same = sum(1 for (x, y) in nxt if (x, y) in prev)
    cells = len(nxt)
    changed = Counter(a - old[j] for j, a in minima.items())
    service = sum(
        u[t] for t in ("compare", "scratch", "visit_list", "output", "minima")
    )
    fresh = (
        sum(
            cold[t]
            for t in ("profile_write", "split", "subjoin", "append", "group_lookup")
        )
        + len(R)
        + len(P)
        + cells
        + service
    )
    retained = (
        sum(u.values()) - u["write_score"] - u["read_old"] - u["remove_score"] + same
    )
    inplace = retained - u["delete_profile"] - u["append"]
    balance = sum(untouched(5)) + sum(untouched(4)) - (63 + 31)
    assert fresh - inplace == balance - oldheaders
    # Rebuild from scratch and verify the actual lists of every address.
    for z, G in [(m, R), (probe, P)]:
        assert G == v.regroup(z, words, {}, Counter())
    # Cost if one representative per group is written now instead of all
    # membership links. For a later full service relink the remaining addresses.
    saved = 1050 - len(R) - len(P)
    return (
        u,
        Counter(
            {
                "cold": fresh,
                "score": sum(u.values()),
                "explicit": retained,
                "overwrite": inplace,
                "headers": oldheaders,
                "probe_headers": probeheaders,
                "hits": same,
                "cells": cells,
                "winning": winning,
                "checksum": checksum,
                "saved": saved,
                "return": 1050 + saved,
            }
        ),
        [m, k, oldheaders, fresh - inplace, sorted(changed.items())],
    )


def run():
    data = v.t.read("boundarydraws", 55)[0]
    assert data["key"] == "new-6-0"
    baseline = v.t.read("movement_tape", 60)
    total = Counter()
    sums = Counter()
    rows = []
    for y in combinations(range(2, 11), 4):
        a, b, r = work(data["words"], 3 + sum(1 << j for j in y))
        total += a
        sums += b
        rows.append(r)
    first = baseline["charges"][0]
    assert sums["headers"] == first["group_create"]
    assert total["drop_group"] == first["append"] + first["group_create"]
    assert (
        sums["explicit"] - sums["overwrite"]
        == total["delete_profile"] + first["append"]
    )
    assert sum(sum(x for _, x in row[4]) for row in rows) == 13230
    # Simultaneous flips on tips 0 and 1 leave the same endpoint as the
    # two individual archived updates. Only 4 tips on the receiver side
    # stay unchanged. Preserve the probe catalogue entirely.
    second = baseline["stats"][2]
    probe_fixed = sum(untouched(5)) + 210
    known = sum(untouched(4)) - 63 + probe_fixed
    return {
        "sizes": [untouched(i) for i in (4, 5, 6)],
        "charges": total,
        "sums": sums,
        "rows": rows,
        "same_side": [
            126 * known + 2 * sums["probe_headers"] - sums["headers"],
            known,
            second["cold"],
            sum(r["overwrite"] for r in baseline["stats"][1:3]),
        ],
    }


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.parse_args().out.write_text(
        json.dumps(run(), separators=(",", ":"), sort_keys=True) + "\n"
    )
