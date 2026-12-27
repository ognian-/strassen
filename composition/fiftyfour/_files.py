"""Frozen whole-file splits for LIV's compression trials."""

import gzip
from collections import Counter, defaultdict
from functools import cache
from itertools import pairwise
from math import comb
from pathlib import Path
from random import Random
from subprocess import check_output

from ..liv_pilot.bytebook import P, records
from ..liv_pilot.frames import G, L, change
from ..liv_pilot.shells import index, point

REVISION = "8bf4de459a409ae49642ba0c027a1db4914e79e6"
ROOT = Path(__file__).resolve().parents[2]


def path(t, g):
    return [
        f"composition/campaign{('10_digits', '20_walsh', '24_matrix', '26_extraction')[t]}.md",
        f"composition/{('exchanges', 'geometry', 'grafts', 'ownership')[t]}.py",
        f"artifacts/campaign{(29, 32, 38, 39)[t]}/digits.json",
        f"artifacts/campaign{(20, 22, 23, 26)[t]}/walsh.json",
        f"composition/campaign{('8', '9', '11_math', '12_math')[t]}.md",
    ][g - 13]


def motion(g, n, rng):
    j = rng.randrange(1, 10)
    if g == 11:
        q = j + 1 if j < 9 else 8
    else:
        x, y = point(j)
        q = index(x + 1 if x < 1 else x - 1, y)
    state = (j, q)
    out = bytearray([P[j - 1]])
    for i in range(2, n + 1):
        j = state[1] if rng.randrange(32 if g == 12 else 8) else rng.randrange(1, 10)
        state = change(L if g == 11 else G, state, j)
        out.append(rng.randrange(256) if g == 12 and i % 127 == 0 else P[j - 1])
    return bytes(out)


def synthetic(t, g):
    n = 4093 + t
    rng = Random(540000 + 100 * g + t)
    if g == 1:
        return bytes(rng.randrange(256) for _ in range(n))
    if g == 2:
        return (bytes(rng.randrange(256) for _ in range(11 + t)) * n)[:n]
    if g == 3:
        out = bytearray([rng.randrange(256)])
        while len(out) < n:
            out.append((out[-1] + rng.choice((-1, 0, 1))) % 256)
        return bytes(out)
    out = bytearray()
    if g == 4:
        while len(out) < n:
            out.extend(sum(1 << j for j in rng.sample(range(64), 3)).to_bytes(8, "big"))
    elif g == 5:
        r = 100 + 200 * t
        while len(out) < n:
            out.extend(comb(r, k) % 256 for k in range(r + 1))
            r += 1
    elif g == 6:
        r = 50 + 80 * t
        while len(out) < n:
            for i in range(r + 1):
                v = comb(r, i)
                out.extend(v * comb(r - i, k) % 256 for k in range(r - i + 1))
            r += 1
    elif g in (7, 8, 9):
        table = tuple(x for x, _ in records())
        while len(out) < n:
            j = rng.randrange(32 if g == 9 else len(table))
            x = (1 + 10 * j if g == 8 else table[j]) + rng.choice((-1, 0, 0, 0, 1))
            out.extend(x.to_bytes(2 if g == 9 else 4, "big"))
    elif g in (10, 11, 12):
        return motion(g, n, rng)
    else:
        raise ValueError(g)
    return bytes(out[:n])


def euler(data, rng):
    moves = defaultdict(list)
    for a, b in pairwise(data):
        moves[a].append(b)
    for k in sorted(moves):
        rng.shuffle(moves[k])
    stack = [data[0]]
    out = bytearray()
    while stack:
        d = moves[stack[-1]]
        if d:
            stack.append(d.pop())
        else:
            out.append(stack.pop())
    out.reverse()
    if (
        data[0] != out[0]
        or data[-1] != out[-1]
        or Counter(pairwise(out)) != Counter(pairwise(data))
    ):
        raise AssertionError("Euler trail changed endpoints or arcs")
    return bytes(out)


def variants(g):
    if g in (7, 8, 9):
        return ("original", "shuffle", "records")
    if g in (10, 11, 12):
        return ("original", "shuffle", "euler")
    return "original", "shuffle"


@cache
def source(t, g, variant="original"):
    if t not in range(4) or g not in range(1, 18) or variant not in variants(g):
        raise ValueError((t, g, variant))
    if variant == "original":
        if g <= 12:
            return synthetic(t, g)
        data = check_output(["git", "show", f"{REVISION}:{path(t, g)}"], cwd=ROOT)
        return gzip.compress(data, compresslevel=6, mtime=0) if g == 17 else data
    data = source(t, g)
    seed = 5410000 + 100 * g + t
    if variant == "shuffle":
        x = bytearray(data)
        Random(seed).shuffle(x)
        new = bytes(x)
    elif variant == "records":
        w = 2 if g == 9 else 4
        stop = len(data) // w * w
        chunks = [data[i : i + w] for i in range(0, stop, w)]
        Random(seed + 10000).shuffle(chunks)
        new = b"".join(chunks) + data[stop:]
    else:
        new = euler(data, Random(seed + 20000))
    if Counter(new) != Counter(data):
        raise AssertionError("different byte population")
    return new


@cache
def offsets(t, g):
    n = len(source(t, g))
    rng = Random(5440000 + 100 * g + t)
    return tuple(rng.randrange(n) for _ in range(128)) if n else ()


def cohort(t):
    return {
        f"{g}.{variant}": source(t, g, variant)
        for g in range(1, 18)
        for variant in variants(g)
    }
