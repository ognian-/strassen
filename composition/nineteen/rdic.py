"""Transfer the base-92 identity after deleting one observation row."""

import json
from collections import Counter
from functools import lru_cache

from ..campaign18 import ARCHIVE
from ..eighteen.rdic import basis, indices, prev, u, verify


def run(times, inputs):
    centre = 3085553
    loops = next(c["loops"] for c in u.charts() if c["centre"] == centre)
    obs = {b: u.observe(loops, b) for b in range(2, 257)}
    data = json.loads((ARCHIVE / "rdic.json").read_text())
    proof = next(
        q
        for r in data
        if r["centre"] == centre and r["level"] == 2
        for q in r["proofs"]
        if q["base"] == 92
    )
    verify(proof, obs)
    f = proof["functional"]
    targets = [obs[k][i] for k, i in proof["rows"]]
    aliases = [
        [(b, i) for b, rows in obs.items() for i, v in enumerate(rows) if v == t] for t in targets
    ]

    @lru_cache(None)
    def single(k, drop):
        rows = [v for i, v in enumerate(obs[k]) if i != drop]
        return rows, u.flags(u.reduce_flags(rows))

    records = []
    for b in sorted({k for k, i in aliases[1]}):
        for level in (2, 3):
            tally = Counter()
            example = {}
            for mask in range(1, 64):
                axes = [u.BASES[j] for j in indices(mask)] + [b]
                for drop in [None, *[(k, i) for k in axes for i in range(len(obs[k]))]]:
                    parts = [single(k, drop[1] if drop and drop[0] == k else None) for k in axes]
                    rows = [v for a, _ in parts for v in a]
                    sep = basis(v for _, s in parts for v in s[level - 1])
                    label = "baseline" if drop is None else "deletion"
                    tally[label] += 1
                    if not prev.outside(sep, f):
                        tally[label + "_separate"] += 1
                        continue
                    joint = u.flags(u.reduce_flags(rows, depth=level))[-1]
                    applies = all(v in rows for v in targets)
                    seen = not prev.outside(joint, f)
                    if applies and not seen:
                        raise ArithmeticError("dual")
                    key = "literal" if applies else "alternate" if seen else "lost"
                    tally[label + "_" + key] += 1
                    example.setdefault(label + "_" + key, [mask, drop])
            records.append(dict(base=b, level=level, counts=tally, examples=example))
    return dict(centre=centre, aliases=aliases, proof=proof, records=records)
