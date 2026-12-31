"""Install a receiver / probe profile index and pay for complete turnover on each tip edit."""

import argparse
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

from ..fiftyseven import movement_tips as t

EDITS = ((0, 0), (1, 1), (0, 2), (2, 3))


def leaf(word):
    a = sum((v == "1") << i for i, v in enumerate(word))
    return (a, 63 ^ a, 0)


def join(a, b):
    common = a[0] & b[0], a[1] & b[1]
    empty = 63 ^ (common[0] | common[1])
    return (common[0] | empty, common[1] | empty, a[2] + b[2] + empty.bit_count())


def catalog(m, W, table, work):
    # Every partition maintains its own DAG of subtrees on each side.
    old = table.get(m)
    if old is not None:
        return old
    if not m & (m - 1):
        root = [leaf(W[m.bit_length() - 1])]
    else:
        root = []
        a = (m - 1) & m
        while a:
            if a & m & -m:
                A = catalog(a, W, table, work)
                B = catalog(a ^ m, W, table, work)
                root.extend(join(x, y) for x in A for y in B)
                work["split"] += 1
            a = (a - 1) & m
        work["subjoin"] += len(root)
    table[m] = root
    work["profile_write"] += len(root)
    return root


def regroup(m, W, table, work):
    groups = {}
    rows = catalog(m, W, table, work)
    for i, x in enumerate(rows):
        groups.setdefault(x, []).append(i)
    work["group_lookup"] += len(rows)
    work["group_create"] += len(groups)
    work["append"] += len(rows)
    return groups


def serve(R, P, prev, work):
    nxt = {}
    checksum = 0
    hits = 0
    total = 0
    winning = 0
    expansions = 0
    minima = {}
    for x, probes in P.items():
        least = 100
        choices = []
        for y, receivers in R.items():
            val = prev.get((x, y))
            if val is None:
                val = join(x, y)[2]
            else:
                hits += 1
            nxt[x, y] = val
            if val < least:
                choices = []
                least = val
            if val == least:
                choices.append(receivers)
        for p in probes:
            minima[p] = least
            for names in choices:
                for v in names:
                    checksum += (p + 1) * (v + 1)
                    total += 1
        winning += len(choices)
        expansions += len(probes) * len(choices)
    # Conservatively pay scratch writes for every receiver group per probe
    # profile. Each group can be inserted at most once.
    work.update(
        {
            "read_old": len(nxt) if prev else 0,
            "write_score": len(nxt),
            "remove_score": len(prev),
            "fresh_join": len(nxt) - hits,
            "compare": 2 * len(nxt),
            "scratch": len(nxt),
            "visit_list": expansions,
            "output": total,
            "minima": len(minima),
        }
    )
    return nxt, minima, winning, checksum


def rotate(installed, tip, col, W):
    k = W[tip]
    W[tip] = k[:col] + str(3 - int(k[col])) + k[col + 1 :]
    table, groups, m = installed
    counts = Counter()
    counts["test_subtree"] += len(table)
    for a in list(table):
        if a >> tip & 1:
            counts["delete_profile"] += len(table.pop(a))
    counts["drop_group"] += len(groups) + sum(map(len, groups.values()))
    return (table, regroup(m, W, table, counts), m), counts


def block(words, m):
    W = words.copy()
    work = Counter()
    sides = []
    for z in [m, 2047 ^ m]:
        table = {}
        sides.append((table, regroup(z, W, table, work), z))
    prev = {}
    scores = None
    for step in (None, *EDITS):
        if step:
            tip, col = step
            side = int(not (m >> tip & 1))
            sides[side], work = rotate(sides[side], tip, col, W)
        R, P = (s[1] for s in sides)
        assert sum(map(len, R.values())) == 945 and sum(map(len, P.values())) == 105
        prev, all_scores, winning, checksum = serve(R, P, prev, work)
        change = 0
        if scores:
            change = sum(a != scores[i] for i, a in all_scores.items())
            assert all(abs(a - scores[i]) <= 1 for i, a in all_scores.items())
        scores = all_scores
        details = Counter(
            {
                "change": change,
                "hit": len(prev) - work["fresh_join"],
                "winning": winning,
                "cells": len(prev),
                "charged": sum(work.values()),
                "checksum": checksum,
                "receiver_edit": int(step is not None and m >> step[0] & 1),
                "storage": len(prev)
                + sum(
                    len(g) + sum(map(len, g.values())) + sum(map(len, d.values()))
                    for d, g, _ in sides
                ),
            }
        )
        yield work, details


def run():
    data = t.read("boundarydraws", 55)[0]
    assert data["key"] == "new-6-0"
    charges = [Counter() for _ in range(5)]
    stats = [Counter() for _ in range(5)]
    for chosen in combinations(range(2, 11), 4):
        m = 3 + sum(1 << j for j in chosen)
        for i, (work, details) in enumerate(block(data["words"], m)):
            charges[i].update(work)
            stats[i].update(details)
    for w, s in zip(charges, stats, strict=True):
        no_scores = (
            s["charged"]
            - w["write_score"]
            - w["remove_score"]
            - w["read_old"]
            + s["hit"]
        )
        # Cold index computes the same grouped cells. Its split DAG size depends
        # only on the masks and the number of tips, and only the number of
        # distinct top-level profile keys changes the creation cost.
        cold = (
            sum(
                charges[0][j]
                for j in ("profile_write", "subjoin", "split", "group_lookup", "append")
            )
            + s["storage"]
            - s["cells"]
            - charges[0]["profile_write"]
            - charges[0]["append"]
            + s["cells"]
            + sum(
                w[j] for j in ("compare", "scratch", "visit_list", "output", "minima")
            )
        )
        s.update(
            {
                "cold": cold,
                "maintain": no_scores,
                "overwrite": no_scores - w["delete_profile"] - w["append"]
                if w["delete_profile"]
                else no_scores,
            }
        )
    controls = t.read("coded", 59)["tape"]["service"]
    for i, (tip, col, row) in enumerate(controls, 1):
        assert (tip, col) == EDITS[i - 1]
        assert (
            stats[i]["change"] == row["change"] and charges[i]["output"] == row["tied"]
        )
        assert stats[i]["charged"] < row["full"]
    return {"case": data["key"], "charges": charges, "stats": stats, "edits": EDITS}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    Path(p.parse_args().out).write_text(
        json.dumps(run(), sort_keys=True, indent=2) + "\n"
    )
