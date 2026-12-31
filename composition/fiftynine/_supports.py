"""Compare six proof supports and price the simultaneous indicator queries."""

import argparse
import json
from itertools import combinations
from pathlib import Path

from ..lvii_pilot.gln.client import audit, graft
from ._exports import OLD, OUT, checks, load

ORDER = ("s1", "s1alt", "g1", "g1alt", "tpu", "tpualt")
HIDE = {graft.STEP, graft.GSTEP, graft.ROOT, graft.USE}


def trace(path):
    ids = {}
    edges = {}
    with path.open() as stream:
        for line in stream:
            i, _, n, _, v = line.rstrip("\n").split("\t")
            ids[i] = n
            if n in (graft.ROOT, graft.USE, "SolubleTowers.M.tpt"):
                edges[n] = v.split(",")
    direct = {n: sorted(ids[i] for i in v if i) for n, v in edges.items()}
    assert (
        graft.USE in direct[graft.ROOT] and graft.USE in direct["SolubleTowers.M.tpt"]
    )
    return direct


def inventory(folder, compare):
    previous = load(OLD / "gln_checkpoint.json")["edited"]
    base = load(OUT / "exports.json")["inputs"]
    patterns = {}
    files = {}
    for i, key in enumerate(ORDER):
        path = folder / (key + ".tsv")
        names = audit.names(path)
        sig = checks.digest(path)
        files[key] = {"tsv_sha256": sig, "count": len(names)}
        if i < 4:
            assert (
                len(names)
                == previous[ORDER[i - i % 2]]["new_names" if i % 2 else "old_names"]
            )
        else:
            assert sig == base[key]["tsv_sha256"]
            assert (compare / path.name).samefile(path)
        for name in names:
            patterns[name] = patterns.get(name, 0) | 1 << i
    diff = audit.compare_change(compare, "tpu")
    assert diff["different"] == [graft.USE]
    left, right = [trace(folder / (k + ".tsv")) for k in ORDER[-2:]]
    before = left.pop(graft.USE)
    after = right.pop(graft.USE)
    assert left == right
    table = {}
    for name in sorted(patterns):
        if name in HIDE:
            continue
        row = table.setdefault(str(patterns[name]), [0, []])
        row[0] += 1
        if row[0] <= 3:
            row[1].append(name)
    return {
        "files": files,
        "comparison": diff,
        "direct": left,
        "edit_removed": sorted(set(before) - set(after)),
        "edit_added": sorted(set(after) - set(before)),
        "hidden": {n: patterns[n] for n in sorted(HIDE)},
        "other": table,
    }


def panel(data, old, hide):
    labels = {int(k): names[:] for k, (_, names) in data["other"].items()}
    if not hide:
        for n, i in data["hidden"].items():
            labels.setdefault(i, []).append(n)
    # Complementing a column preserves all distances, but first charge
    # availability of the actual name in at least one original support.
    by_cut = {}
    for i, v in labels.items():
        if i == 63 or old and not i & 21:
            continue
        by_cut.setdefault(min(i, 63 - i), []).extend((i, n) for n in v)
    return {k: sorted(v)[:3] for k, v in sorted(by_cut.items())}


def goals(client, edit):
    return [
        (x, y)
        for x, y in combinations(range(6), 2)
        if (client and x // 2 != y // 2) or (edit and x % 2 != y % 2)
    ]


def solve(menu, pairs, distance):
    # Enumerate multisets in lexicographic order, with at most d copies
    # of each cut. Prune with the maximum remaining pair coverage.
    options = [(i, min(distance, len(items))) for i, items in menu.items()]
    hits = [
        sum(1 << j for j, (x, y) in enumerate(pairs) if (i >> x ^ i >> y) & 1)
        for i, _ in options
    ]
    allbits = (1 << len(pairs)) - 1
    available = [0] * len(pairs)
    for h, (_, limit) in zip(hits, options, strict=True):
        for j in range(len(pairs)):
            if h >> j & 1:
                available[j] += limit
    if min(available) < distance:
        return None
    visits = []

    def seek(state, start, left, remaining):
        visits[-1] += 1
        if not state[0]:
            return []
        if not left or start >= len(hits):
            return None
        must = state[left - 1] if left <= distance else 0
        demand = sum(v.bit_count() for v in state)
        for index in range(start, len(hits)):
            h = hits[index]
            if h & must != must or not h & state[0]:
                continue
            gain = (h & state[0]).bit_count()
            if demand > gain + (left - 1) * min(9, state[0].bit_count()):
                continue
            # The next layer enters the current one only where hit.
            next_state = tuple(
                (a & ~h) | (b & h) for a, b in zip(state, state[1:] + (0,), strict=True)
            )
            cap = remaining if index == start else options[index][1]
            new = index + int(cap == 1)
            if new >= len(hits):
                if not next_state[0]:
                    return [index]
                continue
            rest = seek(
                next_state, new, left - 1, cap - 1 if cap > 1 else options[new][1]
            )
            if rest is not None:
                return [index, *rest]
        return None

    for length in range(distance, 1 + sum(limit for _, limit in options)):
        visits.append(0)
        chosen = seek((allbits,) * distance, 0, length, options[0][1])
        if chosen is not None:
            rows = [
                menu[options[k][0]][chosen[:i].count(k)] for i, k in enumerate(chosen)
            ]
            assert len({n for _, n in rows}) == len(rows) == length
            assert (
                min(sum((m >> x ^ m >> y) & 1 for m, _ in rows) for x, y in pairs)
                >= distance
            )
            return {"labels": rows, "calls": visits}
    raise AssertionError("full menu was feasible")


def prices(data):
    out = {}
    for label, old, hide in [
        ("all", False, False),
        ("old", True, False),
        ("internal", True, True),
    ]:
        menu = panel(data, old, hide)
        out[label] = {"cuts": len(menu)}
        for goal, c, e in [
            ("client", True, False),
            ("edit", False, True),
            ("joint", True, True),
        ]:
            out[label][goal] = [solve(menu, goals(c, e), d) for d in [1, 2, 3]]
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("enable assertions")
    canonical = OUT / "supports.json"
    if args.source:
        assert args.compare
        result = inventory(args.source, args.compare)
    else:
        result = load(canonical)
    result["prices"] = prices(result)
    if args.out:
        args.out.write_text(
            json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
        )
    else:
        assert json.loads(json.dumps(result)) == load(canonical)
        print("verified six supports")
