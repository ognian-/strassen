"""Exact dwell prices for all six-site triality marks, including unknown frames."""

import argparse
import json
from functools import cache
from itertools import combinations
from pathlib import Path

from .waves_exact import (
    BASE,
    BITS,
    LONG,
    STATES,
    WINDOWS,
    alphas,
    bitkeys,
    canonical,
    decide,
    disc,
    escape,
    frames,
    maplist,
    single,
)


def end(v, p, w):
    for _, _, x in maplist(p, w):
        v = (v * v + BASE - 1) // BASE + x
        if v > 2 * BASE:
            return 3 * BASE
    return v


def status(p, w):
    if (r := decide(p))[0] != "?":
        return "T" if r[0] == "0" else "E"
    flag, ex = single(p, w)
    assert flag != "?"
    if flag == "0":
        return "T"
    assert ex[0] + ex[1] <= 2 * WINDOWS
    return "E" if ex[0] + ex[1] <= WINDOWS else "L"


def invariant(g, w):
    table = {bit: alphas(bit, g)[0] for bit in BITS}
    flag = {p: status(p, w) for p in set(table.values())}
    classes = {}
    words = []
    for h in STATES:
        seq = tuple(table[bit] for bit in bitkeys(h))
        code = "".join(flag[p] for p in seq)
        words.append(code)
        if "E" not in code:
            classes.setdefault("".join(sorted(code)), set()).add(canonical(seq))
    safe = sorted({p for row in classes.get("T" * 6, set()) for p in row})
    r = 0
    bounds = []
    for p in safe:
        lo = disc(maplist(p, w))
        assert lo is not None
        r = max(r, lo)
    for p in safe:
        bounds.append(end(r, p, w))
    arcs = sorted(
        {
            (safe.index(p), safe.index(q))
            for row in classes.get("T" * 6, set())
            for p, q in zip(row, row[1:] + row[:1], strict=True)
        }
        | {(j, j) for j in range(len(safe))}
    )
    R = [disc(maplist(p, w)) for p in safe]
    for _ in range(100):
        out = [end(t, p, w) for t, p in zip(R, safe, strict=True)]
        if all(out[i] <= R[j] for i, j in arcs):
            break
        for i, j in arcs:
            R[j] = max(R[j], out[i])
    assert max(R, default=0) < 2 * BASE and all(out[i] <= R[j] for i, j in arcs)
    rival = []
    if safe and max(bounds) > r:
        i, j = [disc(maplist(p, w)) for p in safe].index(r), bounds.index(max(bounds))
        assert (i, j) not in arcs
        rival = [i, j]
        for n in range(1, 9):
            seq = n * maplist(safe[i], w) + maplist(safe[j], w)
            rival.append((escape(seq, 0), disc(seq)))

    late = []
    for k in sorted(classes):
        if k == "T" * 6:
            continue
        if k == "L" * 6:
            assert all(len(set(row)) == 1 for row in classes[k])
            continue
        assert k == "LLTTTT"
        for row in sorted(classes[k]):
            i = next(i for i, p in enumerate(row) if flag[p] == "L")
            a, b, c = (row[i:] + row[:i])[:3]
            assert row[:3] == row[3:]
            # Allow any number of copies of each trailing window.
            seq = maplist(a, w) + maplist(b, w) + maplist(c, w)
            u = disc(seq)
            assert u is not None
            v = end(u, a, w)
            x = end(v, b, w)
            y = end(x, c, w)
            assert y <= u and end(x, b, w) <= x and end(u, c, w) <= u
            late.append({"row": [a, b, c], "bounds": [u, v, x, y]})
    return {
        "pairs": [[p, flag[p]] for p in sorted(flag)],
        "records": {k: len(v) for k, v in sorted(classes.items())},
        "good": safe,
        "arcs": arcs,
        "entering": R,
        "exits": out,
        "rival": rival,
        "radius": r,
        "end": bounds,
        "late": late,
        "words": words,
    }


def decision(code, mask):
    if "E" in code or code == "L" * 6:
        return "1"
    return str(int(any(s == "L" and (mask >> i) & 1 for i, s in enumerate(code))))


def calibration(words):
    # Rows are possible trit interventions. Equal partitions have identical cost.
    unique = {}
    classes = []
    for col in words:
        if col not in classes:
            classes.append(col)
    for j in range(len(STATES)):
        seen = {}
        cut = tuple(seen.setdefault(x[j], len(seen)) for x in classes)
        if len(seen) > 1:
            unique.setdefault(cut, j)
    tests = list(unique)
    k = len(classes)
    allpairs = list(combinations(range(k), 2))
    masks = [
        sum(1 << l for l, (a, b) in enumerate(allpairs) if cut[a] != cut[b])
        for cut in tests
    ]
    aim = (1 << len(allpairs)) - 1
    best = {0: ()}
    for i, mask in enumerate(masks):
        for u, w in list(best.items()):
            v = u | mask
            if v not in best or len(best[v]) > len(w) + 1:
                best[v] = w + (i,)

    @cache
    def adaptive(Q):
        if len(Q) < 2:
            return 0, Q[0]
        cand = []
        for i, cut in enumerate(tests):
            sub = {}
            for j in Q:
                sub.setdefault(cut[j], []).append(j)
            if len(sub) > 1:
                children = [adaptive(tuple(item)) for item in sub.values()]
                cand.append(
                    (1 + max(x[0] for x in children), i, [x[1] for x in children])
                )
        depth, i, kids = min(cand)
        return depth, [unique[tests[i]], kids]

    return {
        "classes": [classes.index(w) for w in words],
        "queries": len(tests),
        "fixed": [unique[tests[i]] for i in best[aim]],
        "adaptive": adaptive(tuple(range(k))),
    }


def run():
    data = [[invariant(g, w) for g in frames()] for w in LONG]
    for x, y in zip(*data, strict=True):
        assert x["words"] == y["words"]
    words = [v.pop("words") for v in data[0]]
    assert [v.pop("words") for v in data[1]] == words
    apart = ["".join(str(int(c != "T")) for c in "".join(col)) for col in words]
    codes = [[s[j : j + 6] for j in range(0, len(s), 6)] for s in apart]
    masks = {}
    for mask in range(64):
        masks[mask] = ["".join(decision(s, mask) for s in col) for col in words]
    true = ["".join(map(max, col)) for col in codes]
    errors = [
        sum(
            a != b
            for row, t in zip(masks[mask], true, strict=True)
            for a, b in zip(row, t, strict=True)
        )
        for mask in range(64)
    ]
    calibrators = {}
    for k, probe in [
        ("isolated", codes),
        ("ordinary", masks[0]),
        ("one extra", masks[1]),
        ("two extra", masks[3]),
        ("corrected", true),
    ]:
        calibrators[k] = calibration(probe[:8])
    return {"records": data, "errors": errors, "calibration": calibrators}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
