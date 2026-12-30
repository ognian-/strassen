"""Recovering pair obligations with prices, mixed intersections and local derivatives."""

import json
from fractions import Fraction
from itertools import combinations, pairwise, product
from pathlib import Path
from time import perf_counter

REQUIRES = ("geometryminus",)
OLD = Path(__file__).resolve().parents[2] / "artifacts/campaign57_pilot/gln_stable.json"
PAIRS = tuple(product(range(6), repeat=2))


def path(rows):
    if len(rows) == 1:
        return rows
    # Ignore archive order. Rebuild the undirected neighbour path.
    ends = [i for i, v in enumerate(rows) if len(v["neighbours"]) == 1]
    assert len(ends) == 2
    ids = [min(ends)]
    while len(ids) < len(rows):
        (j,) = set(rows[ids[-1]]["neighbours"]).difference(ids)
        assert ids[-1] in rows[j]["neighbours"]
        ids.append(j)
    assert ids[-1] == max(ends)
    return [rows[j] for j in ids]


def split(rows):
    base = [min(c["prices"][j] for c in rows) for j in range(20)]
    x, y, z = [], [], []
    for j in range(20):
        word = [c["prices"][j] - base[j] for c in rows]
        if word == list(range(12, -1, -1)):
            x.append(j)
        elif word == list(range(13)):
            y.append(j)
        else:
            assert word == [0] * 13
            z.append(j)
    assert (len(x), len(y), len(z)) == (6, 6, 8)
    hits = rows[0]["cross_minimizers_by_column"]
    assert all(i in hits[j] and j in hits[i] for i, j in product(x, y))
    return base, (x, y, z)


def history(rows, base, groups):
    which = {j: i for i, g in enumerate(groups) for j in g}
    costs = [[p - q for p, q in zip(c["prices"], base, strict=True)] for c in rows]

    def solve(*cols):
        seq = [max(xs[j] for j in cols) for xs in costs]
        return tuple(j for j, v in enumerate(seq) if v == min(seq))

    ordered = {}
    stats = []
    for i, j in product(range(20), repeat=2):
        a, b = solve(i), solve(i, j)
        rec = (a, b)
        assert ordered.setdefault((which[i], which[j]), rec) == rec
    for late in (False, True):
        # The two first choices are forced. Search every assignment on the
        # three label types. Z is the only initial ambiguity.
        subjects = sorted({i if late else (i, j) for i, j in ordered if i == 2})
        found = []
        for answers in product((0, 12), repeat=len(subjects)):
            rule = dict(zip(subjects, answers, strict=True))
            counts, edges = {0: set(), 12: set()}, set()
            for (i, j), (a, b) in ordered.items():
                k = rule[i if late else (i, j)] if i == 2 else a[0]
                assert k in a
                # With both neutral, keep the already installed state.
                answer = min(b, key=lambda x: abs(x - k))
                edges.add(abs(k - answer))
                counts[k].add(answer)
            found.append((sum(map(len, counts.values())), max(edges), answers))
        stats.append({"late": late, "minimum": min(found), "all": sorted(found)})
    return {
        "types": [[i, j, a, b] for (i, j), (a, b) in sorted(ordered.items())],
        "policies": stats,
    }


def compare(cases, labels):
    out = []
    for rec in cases:
        row = path(rec["classes"])
        part = {
            "p": rec["p"],
            "t": rec["t"],
            "classes": len(row),
            "sum": rec["least_price_sum"],
            "length": rec["minimum"],
            "depth": rec["least_depth"],
        }
        if len(row) == 13:
            base, groups = split(row)
            part["base"] = base
            part["groups"] = [[labels[j] for j in g] for g in groups]
            part["history"] = history(row, base, groups)
        out.append(part)
    return out


def hull():
    # Normalized two-list readings. The common 36 is subtracted here.
    full = frozenset(PAIRS)
    questions = [
        frozenset(e for k, e in enumerate(PAIRS) if k >> bit & 1) for bit in range(6)
    ]
    codes = {}
    for pair in PAIRS:
        graph = full - {pair}
        # Only the chosen two labels have zero allowance.
        rejected = [e for e in PAIRS if e in graph]
        assert set(PAIRS).difference(rejected) == {pair}
        word = tuple(len(graph | q) - len(graph) for q in questions)
        assert word not in codes
        codes[word] = pair
        for e in PAIRS:
            assert 1 - (len(graph | {e}) - len(graph)) == (e in graph)
    return {
        "queries": [len(q) for q in questions],
        "codes": [[p, w] for w, p in codes.items()],
    }


def derivative(u, v, weights):
    total = 13 + sum(weights)
    x, y = sum(u), sum(v)
    xy = 0
    for (i, j), m in zip(PAIRS, weights, strict=True):
        x += m * u[i]
        y += m * v[j]
        xy += m * u[i] * v[j]
    return Fraction(total * xy - x * y, total**2)


def signature(u, v):
    return [(7 * u[i] - sum(u)) * (7 * v[j] - sum(v)) for i, j in PAIRS]


def choose(bound):
    domain = range(-bound, bound + 1)
    choices = list(combinations(domain, 6))
    for u, v in combinations(choices, 2):
        seq = signature(u, v)
        if len(set(seq)) < 36 or 0 in seq:
            continue
        if len({Fraction(k * t, (49 + k) ** 2) for t in seq for k in (-1, 1)}) == 72:
            return u, v
    return None


def local():
    assert choose(2) is None
    u, v = choose(3)
    table = {}
    assert derivative(u, v, [1] * 36) == 0
    for k in (-1, 1):
        for j, t in enumerate(signature(u, v)):
            weights = [1] * 36
            weights[j] += k
            observed = derivative(u, v, weights)
            assert observed == Fraction(t * k, (49 + k) ** 2) and observed
            assert observed not in table
            table[observed] = [PAIRS[j], k]
    series = sorted({*table, Fraction(0)})
    return {
        "u": u,
        "v": v,
        "samples": len(series),
        "gap": str(min(b - a for a, b in pairwise(series))),
        "pairs": [[str(t), *table[t]] for t in sorted(table)],
    }


def run(times, inputs):
    prev = json.loads(OLD.read_text())
    more = json.loads((inputs / "geometryminus.json").read_text())
    assert prev["labels"] == more["labels"]
    start = perf_counter()
    cases = [v for v in prev["cases"] if v["t"] > 0] + more["cases"]
    out = compare(cases, prev["labels"])
    times["lattices"] = perf_counter() - start
    return {"signs": out, "hull": hull(), "local": local()}
