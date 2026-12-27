"""Whole-file comparisons and exact subset recovery on a fixed byte budget."""

import json
from itertools import combinations

from ._filecontrols import CODECS, STRIDES
from ._files import variants

ALL = tuple(range(1, 18))
ORDINARY = tuple(g for g in ALL if g not in range(7, 13))
BOOK = (7, 8, 9)
MOTION = (10, 11, 12)
STRATA = {
    "unplanted": (ORDINARY, "original"),
    "book": (BOOK, "original"),
    "motion": (MOTION, "original"),
    "unplanted_shuffle": (ORDINARY, "shuffle"),
    "book_shuffle": (BOOK, "shuffle"),
    "motion_shuffle": (MOTION, "shuffle"),
    "records": (BOOK, "records"),
    "euler": (MOTION, "euler"),
}
LIMITS = (4096, 16384)


def recover(items, budgets=LIMITS):
    """0/1 subset, with a nondominated frontier of (spent, recovered, mask)."""
    frontier = {0: (0, 0)}
    for g, cost, size in items:
        nxt = frontier.copy()
        for paid, (value, negmask) in frontier.items():
            total = paid + cost
            if total <= max(budgets):
                row = (value + size, negmask - (1 << (g - 1)))
                nxt[total] = max(nxt.get(total, row), row)
        # Any cheaper solution with at least this much recovered dominates,
        # since every remaining item is available to either solution.
        frontier = {}
        best = -1
        for paid, row in sorted(nxt.items()):
            if row[0] > best:
                frontier[paid] = row
                best = row[0]
    witnesses = []
    for limit in budgets:
        paid = max(c for c in frontier if c <= limit)
        value, negmask = frontier[paid]
        witnesses.append([value, paid, -negmask])
    return witnesses


def load(inputs):
    keys = {
        f"{t}.{g}.{variant}" for g in ALL for variant in variants(g) for t in (2, 3)
    }
    files = {k: {} for k in sorted(keys)}
    for panel in ("filetrial", "bookfiles", "motionfiles"):
        rows = json.loads((inputs / f"{panel}.json").read_text())["files"]
        if set(rows) != keys:
            raise AssertionError(panel)
        for k, r in rows.items():
            if files[k].keys() & r.keys():
                raise AssertionError("method collision")
            files[k].update(r)
    for row in files.values():
        for s in STRIDES:
            # Supplementary check. A matched file selector can route via the
            # same codec byte on every wrapped standard and framed raw.
            wrappers = [f"{name}/{s}" for name in CODECS.values()]
            row[f"WrappedSelector/{s}"] = [min(row[x][0] for x in wrappers)] * 2
            for env, prefix in (
                ("Book", ("M", "Learned")),
                ("motion_selector", ("motion_",)),
            ):
                title = f"{env}/{s}"
                methods = [
                    v
                    for m, v in row.items()
                    if m.startswith(prefix) and m.endswith(f"/{s}") and m != title
                ]
                if row[title] != list(map(min, zip(*methods, strict=True))):
                    raise AssertionError((env, s, row[title]))
    if len({tuple(sorted(r)) for r in files.values()}) != 1:
        raise AssertionError("missing method")
    return files


def method_name(key):
    return key.rsplit("/", 1)[0]


def leaders(row, s):
    # Compare individual methods. An envelope is no independent rival to an
    # option inside it. Unframed raw supports direct indexing even at s>0.
    options = {
        method_name(m): v[0]
        for m, v in row.items()
        if method_name(m) not in ("Book", "motion_selector", "WrappedSelector")
        and (m == "NativeRaw/0" or m.endswith(f"/{s}"))
    }
    best = min(options.values())
    return [
        best,
        sorted(m for m, v in options.items() if v == best),
        min(v for v in options.values() if v > best) - best,
    ]


def changes(files):
    result = {}
    for k, row in files.items():
        labels = {}
        for s in STRIDES:
            val = row[f"motion_selector/{s}"][0]
            labels[s] = {
                method_name(m)[7:]
                for m, v in row.items()
                if m.startswith("motion_")
                and not m.startswith("motion_selector/")
                and m.endswith(f"/{s}")
                and v[0] == val
            }
        result[k] = [sorted(labels[s]) for s in (0, 256, 64)]
    return result


def run(times, inputs):
    files = load(inputs)
    methods = sorted(next(iter(files.values())))
    totals = {}
    recovery = {}
    best = {}
    for t in (2, 3):
        data = {g: files[f"{t}.{g}.original"] for g in ALL}
        source_sizes = {g: row["NativeRaw/0"][0] for g, row in data.items()}
        for name, (families, v) in STRATA.items():
            total = {
                m: [sum(files[f"{t}.{g}.{v}"][m][j] for g in families) for j in (0, 1)]
                for m in methods
            }
            totals[f"{t}.{name}"] = total
        for name, groups in (("unplanted", ORDINARY), ("all", ALL)):
            recovery[f"{t}.{name}"] = {
                m: [
                    recover((g, data[g][m][j], source_sizes[g]) for g in groups)
                    for j in (0, 1)
                ]
                for m in methods
            }
        for g, row in [*data.items(), ("unplanted", totals[f"{t}.unplanted"])]:
            best[f"{t}.{g}"] = [leaders(row, s) for s in (0, 256, 64)]
    frame = changes(files)
    strict = {
        f"{a}-{b}": [k for k, L in frame.items() if not set(L[i]) & set(L[j])]
        for (i, a), (j, b) in combinations(enumerate((0, 256, 64)), 2)
    }
    return {
        "totals_columns": "cold amortized bytes by method. WrappedSelector is supplementary.",
        "totals": totals,
        "subset_columns": "cold then amortized, each at 4096 then 16384. Recovered bytes, stored bytes, mask with bit g-1.",
        "subsets": recovery,
        "best_columns": "Individual cold methods at sequential, 256, 64. Price, all minimizing names, next distinct gap. Unframed raw supports direct access.",
        "best": best,
        "frame_order": "motion minima at sequential, 256, 64",
        "frames": frame,
        "strict": strict,
    }
