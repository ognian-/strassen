"""Price the remaining masks by exact locality. Large Pell coordinates stay symbolic."""

import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from .variations import (
    build,
    census,
    extend,
    j,
    letters,
    mask,
    projected,
    rank,
    realize,
)


def power(a, k, m):
    x, y = 1, 0
    p, q = a, 1
    d = a * a - 1
    while k:
        if k & 1:
            x, y = (x * p + d * y * q) % m, (x * q + y * p) % m
        p, q = (p * p + d * q * q) % m, (2 * p * q) % m
        k >>= 1
    return x, y


def compact(f, scale):
    # A finite proxy for every charge that survives the preceding projection.
    q = realize(f | 64, scale)
    a = q[0]
    m = 16 * a * a
    u, Y = power(a, 16 * a, m)
    assert Y == 0 and (u - 1) % (4 * a) == 0
    return q


def trials(missing):
    for f in sorted(missing):
        for scale in range(3):
            q = compact(f, scale)
            yield f, scale, -1, q
            for ch in "wgfibstv":
                k = letters.index(ch)
                v = list(q)
                v[k] += 1 << 3056
                if mask(v) == f | 64:
                    yield f, scale, k, tuple(v)


def run(times, inputs):
    v = json.loads((inputs / "variations.json").read_text())
    assert all(r["increment"] == v["ceiling"] - 7265 for r in v["results"].values())
    _, groups, tab, _ = census()
    for f in v["priced"]:
        extend(tab, f, groups)
    missing = {f: extend(tab, f, groups, False) for f in v["remaining"]}
    assert all(not f & 96 for f in missing)
    # The only changed input symbols are c,d,r,u. Verify on the actual
    # graph that none of the surviving charges reads any one of these.
    g, roots, _ = j.p.graph()
    touched = sum(
        1 << i for i, (op, *args) in enumerate(g.nodes) if op == "load" and args[0] in list("cdru")
    )
    assert touched.bit_count() == 4
    owners = sorted(set(u for s in missing.values() for u in s))
    for u in owners:
        assert not u & 96
        for i in j.indices(u):
            assert not g.support[roots[i]] & touched
    data = list(trials(missing))
    tables = [[], []]
    cal = j.calibration()
    for start in range(0, len(data), 96):
        part = data[start : start + 96]
        gr, width, cost = projected([(f | 64, q) for f, _, _, q in part], cal)
        assert gr == groups
        for result, charges in zip(tables, [width, cost]):
            for (f, _, _, q), vs in zip(part, charges, strict=True):
                row = Counter()
                for u, vec in missing[f].items():
                    c = sum(vs[h] for h in gr[u])
                    for k, x in vec.items():
                        row[k] += c * x
                assert all(x.denominator == 1 for x in row.values())
                result.append({k: int(x) for k, x in row.items() if x})
    with TemporaryDirectory() as d:
        exe = build(d, "rank", Path(__file__).parent)
        stats = {key: rank(exe, t) for key, t in zip(["width", "calibrated"], tables)}
    return dict(
        owners=owners,
        masks=len(missing),
        rows=[r[:3] for r in data],
        before=v["ceiling"],
        upper=v["all_ceiling"],
        results=stats,
    )
