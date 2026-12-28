"""A sharp paid degree from a publicly read component and an independent write."""

import json
from collections import Counter
from itertools import combinations
from zlib import decompress

from ..fiftyfour.common import past

REQUIRES = ("jointread",)


def projections(keys):
    # Reconstruct the initial addresses directly on their 44 surviving labels.
    # Include constant menus as well, to give a conservative test.
    data = past(25, "rdic")
    triples = list(combinations(range(47), 3))
    records = []
    for p, X in enumerate(data["results"]):
        for t, word in enumerate(X["allowed"]):
            s = decompress(bytes.fromhex(word))
            for j in keys:
                v = s[44 * j : 44 * j + 44]
                if not min(v):
                    continue
                L = [i for i in range(47) if i not in triples[j]]
                role = [
                    sum(1 << l for l, m in zip(L, v, strict=True) if m >> c & 1)
                    for c in range(3)
                ]
                records.append([p, t, j, [sum(1 << i for i in L), *role]])
    return records


def coefficient(f):
    n = len(f) - 1
    assert (n + 1) & n == 0
    return sum(v * (-1) ** ((i ^ n).bit_count()) for i, v in enumerate(f))


def offers(data):
    axes = data["axes"]
    blocked = {x: v for x, _, _, v in data["packets"]}
    alpha = Counter({tuple(s): v for s, v in data["coefficients"]})

    def bill(w):
        return sum(
            alpha[s] for i in range(1, len(w) + 1) for s in combinations(sorted(w), i)
        )

    cases = Counter()
    examples = {}
    for row in axes:
        for i, j in combinations([u for r in axes if r != row for u in r], 2):
            if blocked[i] >> j & 1 or any(i in a and j in a for a in axes):
                continue
            for x, y in combinations(row, 2):
                if any(blocked[a] >> b & 1 for a in (x, y) for b in (i, j)):
                    continue
                k = alpha[tuple(sorted((x, i, j)))] - alpha[tuple(sorted((y, i, j)))]
                if not k:
                    continue
                W = [
                    [bill(s), bill((y, *s)), bill((x, *s))]
                    for s in ((), (i,), (j,), (i, j))
                ]
                delta = [b - a for _, a, b in W]
                assert coefficient(delta) == k
                crossing = min(delta) < 0 < max(delta)
                quiet = len(set(delta[:-1])) == 1
                cases[k, crossing, quiet] += 1
                for flag, key in (
                    (abs(k) == 3, "strong"),
                    (quiet, "flat"),
                    (crossing, "reverse"),
                ):
                    if flag:
                        examples.setdefault(key, [[y, x], [i, j], W, delta, k])
    return sorted(cases.items()), examples


def run(times, inputs):
    panel = json.loads((inputs / "jointread.json").read_text())
    raw = past(54, "maskreplay")
    assert raw["marks"] == [] and len(raw["packets"]) == 52
    broad = [
        max(
            u
            for _, _, rows in panel["groups"]
            for (k, u, _), n in rows
            if k == j and n > 0
        )
        for j in range(6)
    ]
    assert broad == [8, 5, 6, 7, 4, 5]
    roots = projections(raw["component"])
    assert len(roots) == 22
    specs = []
    for row in panel["tests"]:
        U, b = row["address"]
        assert b == -1
        assert not any([a & U[0] for a in initial] == U for *_, initial in roots)
        L = [b for a, b, *_ in row["rows"]]
        assert len({str(t) for t in L}) == len(L) == 32
        prices = [a for a, *_ in row["rows"]]
        assert prices == [35 + i.bit_count() for i in range(32)]
        specs.append([row["slot"], row["patches"], prices])
    cases, examples = offers(raw)
    demos = {}
    for name, (pair, partners, table, diff, delta) in examples.items():
        rows = []
        for enabled in (0, 1):
            for block in table:
                for t, base in enumerate(specs[0][2]):
                    rows.append(base + block[1 + (t == 31) if enabled else 0])
        assert coefficient(rows) == coefficient(rows[128:]) == delta
        demos[name] = [pair, partners, table, diff, delta, rows]
    return {
        "upper": broad,
        "starts": roots,
        "sensors": specs,
        "cases": cases,
        "tables": demos,
    }
