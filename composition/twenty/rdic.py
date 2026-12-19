"""Restore ordered observations modulo eight before one- or two-row deletions."""

import json
from collections import Counter
from functools import cache
from itertools import combinations

from ..nineteen.rdic import ARCHIVE, basis, indices, prev, u, verify


def encode(v):
    # A sum and a difference lose the top bit of one member of each orbit.
    k = len(v) // 2
    return (
        [(v[i] + v[-i - 1]) % 8 for i in range(k)]
        + [(v[i] - v[-i - 1]) % 8 for i in range(k)]
        + [v[i] % 8 // 4 for i in range(k)]
        + [x % 8 for x in v[k : len(v) - k]]
    )


def decode(code, n):
    k = n // 2
    first = [((code[i] + code[k + i]) % 8) // 2 + 4 * code[2 * k + i] for i in range(k)]
    return tuple(first + code[3 * k :] + [(code[i] - first[i]) % 8 for i in reversed(range(k))])


def run(times, inputs):
    c = 3085553
    loops = next(r["loops"] for r in u.charts() if r["centre"] == c)
    axes = (*u.BASES, 48)
    obs = {b: u.observe(loops, b) for b in axes}
    proof = next(
        q
        for r in json.loads((ARCHIVE / "rdic.json").read_text())
        if r["centre"] == c and r["level"] == 2
        for q in r["proofs"]
        if q["base"] == 48
    )
    verify(proof, obs)
    lift = {(b, i): decode(encode(v), len(v)) for b in axes for i, v in enumerate(obs[b])}
    assert all(v == tuple(x % 8 for x in obs[b][i]) for (b, i), v in lift.items())
    targets = {lift[tuple(k)] for k in proof["rows"]}
    f = proof["functional"]

    @cache
    def part(b, drops):
        rows = [lift[b, i] for i in range(len(obs[b])) if i not in drops]
        return rows, u.flags(u.reduce_flags(rows))

    records = []
    for d in range(3):
        counts = [Counter(), Counter()]
        examples = [{}, {}]
        for m in range(1, 64):
            base = [axes[i] for i in indices(m)] + [48]
            for drops in combinations([(b, i) for b in base for i in range(len(obs[b]))], d):
                parts = [part(b, tuple(j for a, j in drops if b == a)) for b in base]
                rows = [v for r, _ in parts for v in r]
                joint = u.flags(u.reduce_flags(rows))
                for i in (1, 2):
                    sep = basis(v for r, s in parts for v in s[i])
                    if not prev.outside(sep, f):
                        key = "separate"
                    elif prev.outside(joint[i], f):
                        key = "lost"
                    elif targets <= set(rows):
                        key = "literal"
                    else:
                        key = "alternate"
                    if key == "lost" and targets <= set(rows):
                        raise ArithmeticError("dual")
                    counts[i - 1][key] += 1
                    examples[i - 1].setdefault(key, [m, drops])
        records.append(dict(drops=d, counts=counts, examples=examples))
    return dict(proof=proof, centre=c, addresses=len(lift), columns=len(loops), records=records)
