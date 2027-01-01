"""A marked tilted multiplication before and after each actual moving path."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import pairwise
from math import isqrt
from pathlib import Path

from composition.lvi_pilot import transport as T

from .waves_law import (
    BITS,
    LONG,
    STATES,
    WINDOWS,
    alphas,
    bitkeys,
    decide,
    motion,
    powers,
    trap,
)

BASE = (1 << 90) * 80 * 841
DISP = BASE // 40960
UNIT = BASE // (80 * 841)
assert DISP * 40960 == UNIT * 841 * 80 == BASE


def cycle(word):
    p = T.path(word)
    return tuple((b[0] - a[0], b[1] - a[1]) for a, b in pairwise(p)) * 2


@cache
def maplist(pair, word):
    v = cycle(word)
    assert len(v) == WINDOWS
    out = []
    for j, (x, y) in enumerate(v):
        a, b = pair[j % 2] * UNIT - x * DISP, -y * DISP
        r = isqrt(a * a + b * b - 1) + 1
        assert (r - 1) ** 2 < a * a + b * b <= r * r and r < BASE
        out.append((a, b, r))
    return out


def disc(seq):
    val = 0
    for _ in range(512):
        u = val
        for _, _, c in seq:
            val = (val * val + BASE - 1) // BASE + c
            if val > 2 * BASE:
                return None
        if val <= u:
            return u
    return None


def escape(seq, t):
    x = y = e = 0
    for j in range(1, len(seq) * 4 + 1):
        a, b, _ = seq[(t + j - 1) % len(seq)]
        e = ((2 * (abs(x) + abs(y)) + e) * e + BASE - 1) // BASE + 2
        x, y = (x * x - y * y) // BASE + a, 2 * x * y // BASE + b
        if x * x + y * y > (2 * BASE + e) ** 2:
            return j, t, isqrt(x * x + y * y) - e
        if e >= 2 * BASE:
            break
    return None


@cache
def single(pair, w):
    if (known := decide(pair))[0] != "?":
        return known[0], None
    seq = maplist(pair, w)
    if r := disc(seq):
        return "0", r
    for t in (0, 1, 16, 30, 40):
        if ex := escape(seq, t):
            return "1", ex
    return "?", None


def canonical(x):
    return min(x[i:] + x[:i] for i in range(len(x)))


@cache
def shared(rec, w):
    if any(decide(p)[0] == "1" for p in rec):
        return "1", "old"
    for p in rec:
        flag, ex = single(p, w)
        if flag == "1" and ex and ex[0] + ex[1] <= WINDOWS:
            return "1", "early"
    if all(decide(p)[0] == "0" for p in rec) and trap(rec):
        return "0", "old"
    seq = [a for p in rec for a in maplist(p, w)]
    if disc(seq):
        return "0", "disc"
    for i, p in enumerate(rec):
        if single(p, w)[0] == "0":
            continue
        for d in (0, 1, 16, 30, 40):
            if escape(seq, WINDOWS * i + d):
                return "1", "late"
    return "?", "miss"


def panel(g, w):
    table = {bit: alphas(bit, g)[0] for bit in BITS}
    codes = []
    joint = []
    proof = Counter()
    for h in STATES:
        rec = tuple(table[b] for b in bitkeys(h))
        codes.append("".join(single(p, w)[0] for p in rec))
        flag, how = shared(canonical(rec), w)
        joint.append(flag)
        proof[how] += 1
    errors = Counter(
        (max(c), s) for c, s in zip(codes, joint, strict=True) if max(c) != s
    )
    return {
        "codes": codes,
        "joint": "".join(joint),
        "tally": dict(Counter("".join(codes))),
        "summary": dict(Counter(joint)),
        "proof": dict(proof),
        "OR_errors": [[list(k), n] for k, n in errors.items()],
    }


def frames():
    return powers(motion(LONG[0])) + [None]


def run():
    groups = [[panel(g, w) for g in frames()] for w in LONG]
    pairs = sorted({alphas(bit, g)[0] for g in frames() for bit in BITS})
    tests = [[p, *(single(p, w) for w in LONG)] for p in pairs if decide(p)[0] == "?"]
    return {"scale": BASE, "short": tests, "groups": groups}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
