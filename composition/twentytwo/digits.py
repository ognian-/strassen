"""A covered six-base menu and an independent uniform sample outside the leaders."""

import json
from collections import Counter
from itertools import chain, combinations
from math import comb, prod
from pathlib import Path
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..campaign21 import ARCHIVE
from ..nine.matrix import build
from ..seventeen import digits as old


def samples():
    panel = json.loads((ARCHIVE / "digits.json").read_text())
    leaders = [r[0] for r in panel["classes"][:8]]
    rest = [i for i in range(len(panel["classes"])) if i not in leaders]
    train = sorted(leaders + Random(22061).sample(rest, 32))
    seen = set(train)
    extra = set()
    rng = Random(22062)
    while len(extra) < 60000:
        w = tuple(sorted(rng.sample(rest, 6)))
        if not seen.issuperset(w):
            extra.add(w)
    return leaders, train, sorted(extra)


def mass(weights):
    # Sixth elementary symmetric polynomial, excluding repeated classes.
    profile = [1] + [0] * 6
    for v in weights:
        for i in range(6, 0, -1):
            profile[i] += v * profile[i - 1]
    return profile[-1]


def verify(words, first, witnesses):
    controls = []
    for w in words.values():
        bases = [first[i] for i in w]
        readings = []
        for loops, f in witnesses:
            rows = {b: old.u.observe(loops, b) for b in (*old.u.BASES, *bases)}
            vals = [
                old.arrival([r for b in (*old.u.BASES, *bs) for r in rows[b]], f)
                for bs in [bases, *combinations(bases, 5)]
            ]
            readings.append(vals)
        if readings[0] != readings[1]:
            raise ArithmeticError("original loops")
        controls.append([list(w), bases, readings[0]])
    return controls


def run(times, inputs):
    leaders, train, extra = samples()
    witnesses = list(old.controls())
    weights, first, target, limit, runs = old.quotient(*witnesses[0])
    other = old.quotient(*witnesses[1])
    if other != (weights, first, target, limit, runs) or list(weights) != list(other[0]):
        raise ArithmeticError("quotients")
    if sum(sorted(map(len, weights), reverse=True)[:6]) > 160:
        raise ArithmeticError("row pool")
    args = [f"{len(weights)} {target}"]
    for rows in weights:
        args.append(" ".join(map(str, [len(rows), *chain.from_iterable(rows)])))
    args.extend([" ".join(map(str, train)), str(len(extra))])
    args.extend(" ".join(map(str, w)) for w in extra)
    with TemporaryDirectory(prefix="xxii-digits-") as tmp:
        result = check_output(
            [build(tmp, "digits", Path(__file__).parent)], input=("\n".join(args) + "\n").encode()
        )
    totals = Counter()
    masses = Counter()
    choices = {}
    strict = {}
    counts = list(weights.values())
    lead = set(leaders)
    pilot_size = comb(len(train), 6)
    for i, (w, code) in enumerate(zip(chain(combinations(train, 6), extra), result, strict=True)):
        kind = "sample" if i >= pilot_size else "leaders" if not lead.isdisjoint(w) else "outside"
        t, r = divmod(code - 1, 4)
        key = (kind, t + 1, r + 1)
        totals[key] += 1
        masses[key] += prod(counts[j] for j in w)
        choices.setdefault(key, w)
        if r < t:
            strict[w] = w
    if sum(masses[k] for k in totals if k[0] != "sample") != mass(counts[i] for i in train):
        raise ArithmeticError("covered mass")
    examples = verify(choices, list(first.values()), witnesses)
    for (_, t, v), (_, _, status) in zip(totals, examples, strict=True):
        if (t, v) != (min(status[1:]), status[0]):
            raise ArithmeticError("full replay")
    return {
        "leaders": leaders,
        "menu": train,
        "sample": len(extra),
        "seeds": [22061, 22062],
        "strict": verify(strict, list(first.values()), witnesses),
        "examples": examples,
        "transitions": [[*key, totals[key], masses[key]] for key in totals],
        "distinct": comb(len(weights), 6),
        "uncovered": comb(len(weights), 6) - sum(totals.values()),
        "actual": comb(limit - 1, 6),
        "repeated": comb(limit - 1, 6) - mass(counts),
        "unseen_distinct_mass": mass(counts) - sum(masses.values()),
    }
