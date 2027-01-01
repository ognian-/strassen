"""When a longer physical loop supplies the missing dwell."""

import json
from functools import cache
from math import isqrt
from pathlib import Path

from ..sixtyone import waves_exact as e
from ..sixtyone import waves_law as law
from ..sixtyone import waves_path as paths
from ._write import emit

LATE = (19860, 13784)
B = (10580, 18888)
C = (10580, 5784)
S = e.BASE


@cache
def seq(pair, w):
    out = []
    for j, (x, y) in enumerate(e.cycle(w)):
        a, b = pair[j % 2] * e.UNIT - x * e.DISP, -y * e.DISP
        r = isqrt(a * a + b * b - 1) + 1
        assert r < S
        out.append((a, b, r))
    return out


@cache
def check(pair, w):
    c = seq(pair, w)
    if (r := e.disc(c)) is not None:
        return "T", r
    for i in [0, 1, 16, 30, len(c) // 2 - 1]:
        if (d := e.escape(c, i)) is not None:
            return ("E" if d[0] + i <= len(c) else "L"), d
    return "?", None


def end(pair, w, r):
    for _, _, x in seq(pair, w):
        r = (r * r + S - 1) // S + x
        if r > 2 * S:
            return 3 * S
    return r


def bundle(letters, stops):
    # All allowed transitions, self-loops and possible choices of physical path.
    good = set()
    arcs = set()
    rare = set()
    found = []
    for frame in letters:
        codes = []
        for row in frame:
            status = "".join(stops[v] for v in row)
            if set(status) == {"T"}:
                good.update(row)
                arcs.update(zip(row, row[1:] + row[:1], strict=True))
            if "E" not in status and set(status) == {"L", "T"}:
                at = status.index("L")
                rare.add(row[at:] + row[:at])
            codes.append(status)
        found.append(codes)
    return sorted(good), sorted(arcs | {(p, p) for p in good}), sorted(rare), found


def trap(words, good, arcs):
    radius = {p: max(check(p, w)[1] for w in words) for p in good}
    for _ in range(120):
        out = {p: max(end(p, w, r) for w in words) for p, r in radius.items()}
        if all(out[a] <= radius[b] for a, b in arcs):
            return [[p, radius[p], out[p]] for p in good]
        for a, b in arcs:
            radius[b] = max(radius[b], out[a])
    return []


def late(words, short=None):
    if short is None:
        short = words
    # Covers arbitrary numbers of B and C copies at either location.
    v = [0] * 3
    for _ in range(256):
        a, b, c = v
        t = [
            max(end(C, w, max(a, c)) for w in words),
            max(end(LATE, w, a) for w in short),
            max(end(B, w, max(b, c)) for w in words),
        ]
        if all(x <= y for x, y in zip(t, v)):
            return [v, t]
        if max(t) > 2 * S:
            return []
        v = t
    return []


def service(frames, w):
    pairs = sorted({p for frame in frames for row in frame for p in row})
    stat = {p: check(p, w)[0] for p in pairs}
    unsolved = [p for p in stat if stat[p] == "?"]
    if unsolved:
        return {"word": w, "unsolved": unsolved}
    good, arcs, rare, codes = bundle(frames, stat)
    T = trap([w], good, arcs)
    held = late([w]) if rare else []
    actual = []
    for col in codes:

        def score(v):
            return int("E" in v or v == "L" * 6 or ("L" in v and not held))

        actual.append(
            [
                sum(v[0] != "T" for v in col),
                sum(map(score, col)),
                sum(v != "T" * 6 for v in col),
            ]
        )
    return {
        "word": w,
        "table": actual,
        "rare": rare,
        "held": held,
        "late": check(LATE, w),
        "other": [p for p, v in stat.items() if v == "L" and p != LATE],
        "safe": len(good),
        "graph": bool(T),
    }


def run():
    marks = [paths.compare(law.family(k)) for k in (6, 7, 8)]
    physical = []
    for k, data in zip((6, 7, 8), marks):
        assert (
            data["open_match"] and data["closed_match"] and not data["terminal_match"]
        )
        physical.append(
            [
                k,
                data["first_winding"],
                data["first_frame"],
                [v["seam"] for v in data["readouts"]],
                law.itinerary(k),
            ]
        )
    frames = []
    for g in e.frames() + list(map(law.motion, law.family(6))):
        table = {x: law.alphas(x, g)[0] for x in law.BITS}
        frames.append([tuple(table[b] for b in law.bitkeys(h)) for h in law.STATES])
    allwords = [w for k in (6, 7, 8) for w in law.family(k)]
    cases = [service(frames, w) for w in allwords]
    pairs = sorted({p for frame in frames for row in frame for p in row})
    same = {p: sorted({check(p, w)[0] for w in allwords}) for p in pairs}
    first = {p: check(p, allwords[0])[0] for p in pairs}
    good, arcs, rare, _codes = bundle(frames, first)
    prior = json.loads(Path("artifacts/campaign61/waves_exact.json").read_text())[
        "groups"
    ][0]
    for previous, col in zip(prior, _codes[:9], strict=True):
        assert previous["codes"] == [
            "".join("0" if t == "T" else "1" for t in s) for s in col
        ]
    fixed = trap(allwords, good, arcs)
    late_bound = late(allwords, allwords[:2])
    assert late_bound and fixed and rare == [(LATE, B, C, LATE, B, C)]
    witness = []
    for i, w in enumerate(allwords):
        for v in allwords:
            for tag, p in enumerate([LATE, B]):
                if tag and i < 2:
                    continue
                dist, start, bound = e.escape(seq(LATE, w) + seq(p, v), 0)
                assert (
                    not start
                    and dist <= len(seq(LATE, w)) + len(seq(p, v))
                    and bound > 2 * S
                )
                witness.append([i, allwords.index(v), tag, dist, bound])
    assert all(v["graph"] and not v["other"] for v in cases)
    assert [v["table"][6][1] for v in cases] == [237, 237, 243, 243, 243, 243]
    assert [p for p, values in same.items() if len(values) > 1] == [LATE]
    collisions = []
    for i in [9, 10]:
        a = frames[i]
        hits = [j for j in range(9) if frames[j] == a]
        collisions.append(hits)
    return {
        "witness": witness,
        "collisions": collisions,
        "physical": physical,
        "trials": cases,
        "changed": [[p, v] for p, v in same.items() if len(v) > 1],
        "joint": fixed,
        "arcs": arcs,
        "rare": rare,
        "held": late_bound,
    }


if __name__ == "__main__":
    emit(run)
