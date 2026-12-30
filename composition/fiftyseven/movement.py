"""Small independent transfer certificates on physical LVII boards."""

import functools
import json
import operator
from hashlib import sha256
from itertools import product
from pathlib import Path

BASE = Path(__file__).resolve().parents[2] / "artifacts"


def read(q, n=56):
    return json.loads((BASE / f"campaign{n}" / (q + ".json")).read_text())


def owners():
    from ..fiftyfour._borrow import Routes
    from ..fiftysix import firstvacancy, gateproof, latepacking
    from ..fiftysix._carried import replay
    from ..fiftythree.owners import sources

    original, rosters = sources()
    result = []
    for j, F in enumerate(rosters):
        B = Routes(original, F)
        P, _G, T = firstvacancy.supplies(B)
        paths = firstvacancy.study(B)
        assert paths == read("firstvacancy")[j]
        ordinary = gateproof.verify(B, j)
        assert ordinary["traces"] == read("gateproof")[j]["gate"]["traces"]
        back = read("latepacking")[j]
        assert replay(B, [w[:2] for w in back["path"]], True) == (96, back["path"])
        assert (
            json.loads(json.dumps(latepacking.census(B)))
            == read("latepacking")[j]["impossible"]
        )
        assert {k for k, m in enumerate(P) if 166 in m} == {36}
        assert P[36] == {22, 155, 166}
        assert sorted([sorted(m) for m in T if 166 in m]) == [[45, 166], [166]]
        # No unused physical copy of 36. A later instance cannot pay
        # for the restoration of this original at an earlier address.
        assert B.H[B.P[36]] not in B.unused
        assert [(a, P[a]) for a in range(79, 81)] == [
            (79, {80, 87, 170}),
            (80, {80, 112, 214}),
        ]
        for x in (87, 112):
            assert [m for m in T if x in m] == [{x}]
        rows = []
        for path, edited, old, prices, both in paths["rows"]:
            q = path.index(166)
            assert path[q - 2 : q + 2] == [208, 22, 166, 45]
            C = set(both[-1])
            assert not C & {45, 166} and 36 in edited
            assert not P[78] & {45, 166}
            assert firstvacancy.independent(C, path, T)
            rows.append(
                [path[7], path[-1], len(edited), len(C), prices[-1], prices[-1] + 1]
            )
        assert len(rows) == 8 and min(a[-1] for a in rows) == 109
        result.append(
            {
                "paths": rows,
                "gate": [len(t) for t in ordinary["traces"]],
                "packing": back["impossible"],
            }
        )
    z = read("longdates", 55)[1]
    short = [q for q in read("swaptime", 54)[1]["swaps"] if len(q[3]) > 4]
    long = read("peakdates", 55)[1]["long"]
    assert len(short) + len(long) == len(z["codes"])
    blocked = sum(71 in t[:2] for t in short) + sum(t[4] for t in long if 71 in t[:2])
    assert blocked == 6639
    # In the robust checkpoint example reproduce the first critical branch
    # by literal dates with exactly one option withheld.
    _, (offset, D, raw) = read("chargedcuts")[0][0][3][0]
    assert len(D) == 16

    def response(k):
        w = []
        for i in range(len(D) - 1):
            cut = D[k] if k <= i else D[0]
            options = sorted(
                (
                    D[i]
                    - cut
                    + max(D[-1] - D[t], (D[t - 1] if t > i + 1 else D[0]) - cut),
                    t,
                )
                for t in range(i, len(D))
            )
            w.append([options[1][0], i, options[:2]])
        return max(w)

    cases = [response(k) for k in (4, 5)]
    assert [t[0] for t in cases] == [64, 70]
    assert (raw[0], offset) == (63, 2)
    return {"rosters": result, "blocked": blocked, "checkpoint": cases}


def reward():
    from ..fiftysix.latereward import R

    d = read("latereward")
    values = [v for v, c in d["population"] for _ in range(c)]
    assert (
        len(values) == 440
        and len(set(functools.reduce(operator.iadd, d["triples"], []))) == 18
    )
    assert [values.count(j) for j in (17, 19, 21)] == [149, 6, 39]
    # A deployment chooses which public cohorts share the second address.
    # No seed is individually targetable on this interface.
    blocks = []
    for key, allrows, train, tail in d["cohorts"]:
        assert allrows["H"] == train["H"] + tail["H"]
        assert allrows["gap"] == train["gap"] + tail["gap"]
        assert allrows["r"][2][-1][1][2] == 0
        blocks.append(
            [
                int(key.split("-A")[1].split("-")[0]),
                allrows["H"],
                allrows["gap"],
                train["H"],
                train["gap"],
                tail["H"],
                tail["gap"],
            ]
        )
    candidates = []
    for bits in product(range(2), repeat=len(blocks)):
        chosen = [j for j, b in enumerate(bits) if b]
        candidates.append(
            [
                sum(blocks[j][1] for j in chosen),
                sum(blocks[j][2] for j in chosen),
                [blocks[j][0] for j in chosen],
            ]
        )
    optimum = []
    for gain in range(7):
        minim = min(a for a, n, t in candidates if n == gain)
        optimum.append(
            [gain, minim, [v for a, n, v in candidates if n == gain and a == minim]]
        )
    assert [x[1] for x in optimum] == [0, 5, 12, 20, 29, 38, 53]
    held = [sum(v[j] for v in blocks if v[4]) for j in (5, 6)]
    assert held == [6, 0]
    assert [v[0] for v in blocks if v[6]] == [37, 38]
    private = []
    for k in range(98):
        lower = min(
            sum(
                sorted(
                    max(0, 18 - c) - (18 - c) * s + max(0, 20 - c) - (20 - c) * t
                    for c in values
                )[: 440 - k]
            )
            for s, t in product(range(2), repeat=2)
        )
        if k >= 91:
            assert lower == 97 - k
        assert lower >= 97 - k
        private.append([k, min(6, lower), min(3, lower)])
    # Calibration is a property of the archived corpus and stays labelled
    # as such when a fresh temporal series is available.
    path = "larch3-A18-B18.gDtsiCTc/founder/dictionary.tsv"
    p = R / path
    assert (
        sha256(p.read_bytes()).hexdigest()
        == read("founders", 47)["pins"][path.removesuffix(".tsv")]
    )
    key = next(
        row.split() for row in p.read_text().splitlines() if row.startswith("41\t")
    )
    m, y = (int(a, 16) for a in key[1:3])
    assert m.bit_count() == 6 and y.bit_count() == 1
    assert d["pooled"][0]["H"] == 97
    received = []
    for h in (1, 3, 11, 15, 16, 19, 21, 32, 33, 64, 100):
        # fresh per sweep, retained once, charged standing public bit map.
        def fit(a, b, h=h):
            return min([h * (6 - r) + a * s + b * bool(r), s, r] for r, s, _ in optimum)

        received.append([h, fit(h, 0), fit(2, 0), fit(2, 11), min(h * 6, 194)])
    return {
        "blocks": blocks,
        "cohort_front": optimum,
        "train_to_tail": held,
        "standing": received,
        "private": private,
        "cut": [i for i in range(m.bit_length()) if m >> i & 1],
        "destination": y.bit_length() - 1,
    }


REQUIRES = (
    "forecast",
    "calibrate",
    "validation",
    "sharedmotion",
    "triframe",
    "fivecuts",
    "offsetloss",
)


def clock(cal, old, val):
    """Late withdrawal of all price sensors at a single date."""
    import numpy as np

    from ._displaygame import MS, bands, prices

    # In half-nanoseconds. A paid pending quote also commits its early
    # installation on the preceding nonterminal stop.
    def stage(tail, data, i, fee, bar):
        large = 10**17

        def shift(t, c):
            s = np.full_like(t, large)
            if c <= 600:
                s[:, c:] = t[:, : 601 - c] + MS * c
            return s

        pre, now = fee
        best = np.full_like(tail, large)
        extra = shift(tail, 70)
        for mask in range(4):
            cont = [tail, tail if mask & 1 else extra, tail if mask & 2 else extra]
            offers = [
                np.minimum.reduce([h + c for h, c in zip(cont, q, strict=True)])
                for q in data
            ]
            sight = np.maximum.reduce(offers[:3])
            blind = np.minimum(offers[3], shift(sight, now))
            cost = 40 * mask.bit_count()
            first = shift(blind, cost)
            if i:
                # A public expiry can be spent even if we did not buy.
                first[1:] = np.maximum(first[1:], first[:-1])
                read = sight.copy()
                read[1:] = np.maximum(sight[1:], blind[:-1])
                paid = shift(read, pre + cost)
                if bar is not None:
                    paid = np.maximum(paid, MS * (pre + cost) - bar)
            else:
                paid = first
            if bar is not None:
                first = np.maximum(first, -bar)
            best = np.minimum(best, np.minimum(paid, first))
        return best

    def solve(grid, fees, h=9, bar=None, frozen=None):
        clear = np.zeros((3, 601), dtype=np.int64)
        if bar:
            clear[:] = -bar[h]
        live = clear
        for i in reversed(range(h)):
            stop = bar[i] if bar and i else None
            missing = stage(clear, grid[i], i, [601, 601], stop)
            same = stage(live, grid[i], i, fees[i], stop)
            live = np.maximum(missing, same)
            if frozen == i:
                clear = missing
            else:
                clear = stage(clear, grid[i], i, fees[i], stop)
        return int(clear[2, -1]), int(live[2, -1])

    original = [(35, 100)] * 9
    measured = [
        [
            max((val[k]["old"]["runs"][i][j] + 999999) // 1000000 for k in ("a", "b"))
            for j in (3, 4)
        ]
        for i in range(9)
    ]
    result = []
    for common, group, kind, optional, _ in old["calibrated"]:
        if group not in ("life", "concurrency") or kind != "rectangle":
            continue
        data = prices(bands(cal, common, group, kind))
        for charge in (original, measured):
            cutoff = [0] + [solve(data, charge, h)[0] for h in range(1, 10)]
            fixed, late = solve(data, charge, bar=cutoff)
            public = [solve(data, charge, bar=cutoff, frozen=i)[0] for i in range(9)]
            if charge == original:
                assert cutoff == optional[0] and fixed == optional[1]
            assert late >= max(public) >= fixed
            result.append(
                [
                    common,
                    group,
                    charge == measured,
                    cutoff[-1],
                    fixed,
                    public,
                    late,
                    late <= 5201 * MS,
                ]
            )
    assert len(result) == 8
    nominal = prices(bands(cal, False, "nominal", "common"))
    comparisons = []
    for fee in (original, measured):
        base, late = solve(nominal, fee)
        B = [solve(nominal, fee, frozen=i)[0] - base for i in range(9)]
        assert late - base >= max(B)
        comparisons.append([base, B, late - base])
    assert [t[0] for t in comparisons] == [11462 * MS, 12554 * MS]
    return {"measured_ms": measured, "nominal": comparisons, "exit": result}


def motion(pair, closure, hidden, offset):
    pairprice = []
    for row in pair["calibration"]:
        if row["law"] != "trace" or row["power"] >= 4:
            continue
        a = row["arrows"]
        # Positive integer multiplicities of all directed challenges.
        assert len(a) == 6 and len({tuple(x) for x, _, _ in a}) == 3
        assert {(tuple(x), tuple(y)) for x, y, _ in a} == {
            (tuple(y), tuple(x)) for x, y, _ in a
        }
        counts = []
        for i in (0, 1):
            counts.append(sum(k for x, y, k in a if x[i] == y[i]))
        assert not any(x == y for x, y, _ in a)
        pairprice.append([row["power"], counts])
    assert closure["size"] == 96 and closure["orbits"] == 59884
    assert sum(r[4] for r in closure["classes"]) == 96**3
    assert len(hidden["positive"]["candidates"]) == 6
    assert (
        min(
            c["minimum"][0]
            for a in offset["lengths"]
            for c in a["cases"]
            if c["minimum"]
        )
        == 10
    )
    return {
        "exposures": pairprice,
        "calibrations": len(pair["calibration"]),
        "cover_words": closure["size"] ** 3,
        "compatible": len(hidden["positive"]["candidates"]),
        "gaps": 10,
    }


def run(times, inputs):
    z = {name: json.loads((inputs / f"{name}.json").read_text()) for name in REQUIRES}
    return {
        "transfer": owners(),
        "actions": reward(),
        "knots": motion(
            z["sharedmotion"], z["triframe"], z["fivecuts"], z["offsetloss"]
        ),
        "display": clock(z["calibrate"], z["forecast"], z["validation"]),
    }
