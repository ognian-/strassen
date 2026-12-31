"""Last 29-leaf reverse bound on three physical triangles."""

import subprocess
from collections import defaultdict
from io import StringIO
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftynine._triangle import box
from ..fiftynine.planes import partitions
from .observations_design_triangle import ANS, WORDS

M = [w for w in WORDS if ANS[w].bit_count() == 3]
ALL = (1 << 81) - 1
TILES = list(product(M, repeat=2))
MASKS = list(map(box, TILES))
INDEX = {x: i for i, x in enumerate(TILES)}


def parts():
    # A two-board tiling has at least one axis with a single orientation.
    found = defaultdict(set)
    for swap, r in product((False, True), partitions()):
        for seq in product(partitions(), repeat=3):
            z = [
                INDEX[(y, x) if swap else (x, y)]
                for x, C in zip(r, seq, strict=True)
                for y in C
            ]
            assert sum(MASKS[t] for t in z) == ALL
            D = [(0, ())]
            for t in z:
                D += [(bits | MASKS[t], used + (t,)) for bits, used in D]
            for b, used in D:
                found[b].add(tuple(sorted(used)))
    return found


def orbits(found):
    actions = []
    for p in permutations((0, 1, 3)):
        z = (p[0], p[1], 5 - p[2], p[2], 5 - p[1], 5 - p[0])
        actions.append({w: sum(1 << z[i] for i in range(6) if w >> i & 1) for w in M})
    assert all(set(g.values()) == set(M) for g in actions)
    maps = [
        [MASKS[INDEX[(a[x], b[y]) if rev else (b[y], a[x])]] for x, y in TILES]
        for a, b, rev in product(actions, actions, (0, 1))
    ]
    seen = set()
    for b in sorted(found):
        if b in seen:
            continue
        C = min(found[b])
        for g in maps:
            k = sum(g[x] for x in C)
            assert k in found
            seen.add(k)
        yield b
    assert len(seen) == len(found)


def components(S):
    # Dimension of the space supported in S is components minus one.
    rows, cols = partitions()
    edges = [
        (i, j + 3)
        for i in range(3)
        for j in range(3)
        if ANS[rows[i]] & ANS[cols[j]] & ~S
    ]
    colors = list(range(6))
    for i, j in edges:
        colors = [colors[i] if c == colors[j] else c for c in colors]
    return colors


def special():
    rows, cols = partitions()
    checks = 0
    for v in M:
        H = ANS[v]
        if (H & 63).bit_count() != 1:
            continue
        for g in (*rows, *cols):
            if H & ANS[g] & 63:
                assert len(set(components(H | ANS[g]))) == 2
                checks += 1
        if H & 56:
            colors = components(H | 56)
            assert len(set(colors)) == 2
            for scale in [1, -1]:
                minus = sum(
                    ANS[r] & ANS[c]
                    for i, r in enumerate(rows)
                    for j, c in enumerate(cols)
                    if (colors[i] - colors[j + 3]) * scale < 0
                )
                assert minus & ~H and minus & ~56
                checks += 1
    return checks


def prepare(found, reps):
    f = StringIO()
    assert len(TILES) == 289
    low = (1 << 64) - 1
    for i, (a, b) in enumerate(TILES):
        links = sum(
            1 << j
            for j, (x, y) in enumerate(TILES)
            if (a & x).bit_count() >= 2 and (b & y).bit_count() >= 2
        )
        print(
            MASKS[i] >> 64,
            MASKS[i] & low,
            *[(links >> (64 * j)) & low for j in range(5)],
            file=f,
        )
    for t in reps:
        print(len(found[t]), len(found[ALL ^ t]), t.bit_count() // 9, file=f)
        for A in [found[t], found[ALL ^ t]]:
            for x in sorted(A):
                print(*x, file=f)
    return f.getvalue()


def run():
    found = parts()
    reps = list(orbits(found))
    data = prepare(found, reps)
    with TemporaryDirectory() as work:
        binary = Path(work) / "reverse"
        subprocess.run(
            [
                "g++",
                "-std=c++17",
                "-O2",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                binary,
            ],
            check=True,
        )
        result = subprocess.run(
            [binary], check=True, input=data, capture_output=True, text=True
        )
    records = []
    total = 0
    for i, (t, line) in enumerate(zip(reps, result.stdout.splitlines(), strict=True)):
        j, r, n, v, w, z = map(int, line.split())
        assert i + 1 == j and r * 9 == t.bit_count()
        a = len(found[t])
        b = len(found[ALL ^ t])
        subtotal = a * b * v * w + b * b * z
        records.append([str(t), r, a, b, v, w, z, subtotal, n])
        total += subtotal
    return {
        "patterns": special(),
        "tilings": len(found[ALL]),
        "parts": len(found),
        "checked": total,
        "admissible": 0,
        "orbits": records,
    }
