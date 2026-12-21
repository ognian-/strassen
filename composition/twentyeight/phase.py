"""Intervention windows with paid current and sign readings."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentyseven import chiral as cur
from ..twentyseven import phase as last
from .common import HERE, XXIV, XXV, get

p = last.p
old = last.old


def source():
    clocks = p.extend(get("clocks", XXV))
    cases, windows = p.scenarios(
        get("phase", XXIV)["jones"], get("phase", XXV)["jones"], clocks
    )
    assert len(cases) == 20 and old.SIGNS == [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    return clocks, cases, windows


def queries(target, clocks, cases, windows):
    # All endpoint comparisons at 1024 use one clock-unit interval
    # of width 10^-22 for each physical moment.
    scale = 10**22
    with target.open("w") as out:
        moments = []
        for a, b in clocks["K"][6][1:3]:
            left = a * scale // clocks["scale"]
            assert left == b * scale // clocks["scale"]
            moments.append(left)
        print(scale, *moments, file=out)
        print(*old.old.DEG, file=out)
        for stage, w, _ in cases:
            assert max(w) <= 9 and min(w) > 0
            print(stage, *w, file=out)
        for t in windows:
            flags, work, z = t
            assert sum(map(sum, z)) * 9 < 30000000
            print(*flags, file=out)
            cols = [p.single(t, i) for i in range(16)]
            for s in range(1 << 14):
                for j in range(14):
                    if not s >> j & 1:
                        print(*(u[j][s] for u in cols), file=out)


def certified(line, cases, clocks, windows):
    stage, mask, lo, hi, j, n, a, b, c, *path = line
    assert path[0] == j and len(set(path)) == len(path)
    first, last1 = [(0, 6, 7)[i] for i in (lo, hi)]
    order = path + sorted(set(range(14)) - set(path))
    subset = [
        q
        for i, q in enumerate(cases)
        if (q[0] == stage or stage == 2) and mask >> (i % 4) & 1
    ]
    forms = p.alternatives(subset, order, windows)
    cert = p.certify(forms, clocks, first, last1)
    point = cert["peak"]
    assert tuple(point[1:]) == (a, b, c)
    return dict(
        segment=[first, last1],
        stage=stage,
        signs=mask,
        first=j,
        visits=n,
        path=path,
        price=point,
        slack=min(
            (r["margin"] for r in cert["bounds"] if r["margin"] is not None),
            default=None,
        ),
    )


def readers(windows):
    from . import chiral

    counts = get("fibres")
    labels = counts["labels"]
    tables = last.records(windows)
    matrices = [
        [
            [j for r, j in enumerate(table) if i < 0 or not (t[0][i] >> r & 1)]
            for t, table in zip(windows, tables)
        ]
        for i in range(-1, 14)
    ]
    groups = {}

    def add(name, i, price, f, scores):
        passed = []
        for key, x in labels.items():
            meets = len(set(zip(scores, x))) == len(set(scores))
            if meets:
                passed.append(key)
        responses = [[sum(f[j] for j in row) for row in pair] for pair in matrices]
        groups.setdefault(name, []).append([i, price, passed, responses])
        return responses[0]

    trials = get("equality")["trials"]
    prior = cur.records(cur.prior.parity_probes())
    for i, (r, oldrow) in enumerate(zip(prior, counts["rows"], strict=True)):
        k, rot, s, a, b, pos, fee, even, odd, f = r
        assert r[:7] == oldrow[:7]
        vals = []
        for weights, _, _ in trials:
            base = sum(
                f[j & 255] * d for j, d in zip(cur.jones.LETTERS, weights, strict=True)
            )
            vals.extend(base + y + e * f[32] for e in [0, 1] for y in [even, odd])
        assert vals == oldrow[7]
        answers = add(str(k) + "/" + str(rot), i, fee, f, vals)
        if r[:6] == [0, 1, last.D[0], 2, 3, 0]:
            assert answers == [39, 42] and fee == 9
            groups["nine"] = [groups["0/1"][-1]]
    for key in ["0/1", "0/8", "1/1", "1/8"]:
        assert len(groups[key]) == 240
        for marker in labels:
            assert (
                sum(marker in r[2] for r in groups[key])
                == counts["profiles"][marker]["counts"][key]
            )

    for i, ((tag, fee, f), row) in enumerate(
        zip(chiral.readers(), chiral.records(), strict=True)
    ):
        assert row[:2] == [tag, fee]
        assert add("magnus", i, fee, f, row[2]) == row[3]
    assert len(groups["magnus"]) == 2436
    support = {}
    for key, rows in groups.items():
        subs = {}
        for tag in ["any", *labels]:
            good = [r for r in rows if tag == "any" or tag in r[2]]
            fees = []
            for pos in range(15):
                ok = [r for r in good if len(set(r[3][pos])) == 2]
                fee = min((r[1] for r in ok), default=None)
                tied = [r[0] for r in ok if r[1] == fee]
                fees.append([len(ok), fee, tied])
            subs[tag] = dict(total=len(good), fees=fees)
        support[key] = subs
    return dict(
        records=[list(map(len, x)) for x in matrices],
        rows={k: v for k, v in groups.items() if k != "nine"},
        menus=support,
    )


def policies(archive, ordrows, clocks):
    lookup = {
        (tuple(r["segment"]), r["stage"], r["signs"], r["first"]): i
        for i, r in enumerate(ordrows)
    }
    partitions = [[15]] + [[i, i ^ 15] for i in range(1, 8)] + [[1, 6, 8], [1, 2, 4, 8]]

    # Scores are reduced endpoint polynomials. Adding a reader fee
    # changes the constant and leaves the maximizing time unchanged.
    def add(q, f):
        t, a, b, c = q
        return t, a + f, b, c

    def mm(points, sgn=1):
        info = old.maximum(points, clocks, sgn)
        return info["polynomial"], info["ties"]

    out = []
    for segment in p.SEGMENTS:

        def direct(stage, mask, j):
            choices = [
                lookup[(segment, stage, mask, i)] for i in (range(14) if j < 0 else [j])
            ]
            v, ties = mm([tuple(ordrows[i]["price"]) for i in choices], -1)
            return v, [choices[i] for i in ties]

        table = [
            [[direct(s, i, j) for j in range(-1, 14)] for i in range(1, 16)]
            for s in (0, 1, 2)
        ]
        signals = []
        for k, masks in enumerate(partitions):
            unit = int(k > 0)

            def score(pos, fee):
                n = archive["records"][pos]
                points = []
                for s in [0, 1]:
                    for i in masks:
                        q = table[s][i - 1][pos][0]
                        points.append(add(q, unit + n[s] * fee))
                return mm(points)[0]

            raw = [table[2][i - 1][0][0] for i in masks]
            baseline = add(mm(raw)[0], unit)
            perfect = score(0, 0)
            assert (
                old.bounds(perfect, clocks)[1] <= old.bounds(baseline, clocks)[0]
                or perfect == baseline
            )
            lines = {}
            for key, items in archive["menus"].items():
                row = {}
                for tag, item in items.items():
                    fees = item["fees"]
                    if not any(z[0] for z in fees):
                        continue
                    before = score(0, fees[0][1]) if fees[0][0] else None
                    after = [
                        (j, score(j + 1, t[1])) for j, t in enumerate(fees[1:]) if t[0]
                    ]
                    best, ties = mm([u[1] for u in after], -1) if after else (None, [])
                    # Sign obtained before any test, with optional
                    # acquisition of the stage after a branch-specific first.
                    adaptive = []
                    for m in masks:
                        cols = [(-2, add(table[2][m - 1][0][0], unit))]
                        for pos, (_, fee, _) in enumerate(fees):
                            if fee is None:
                                continue
                            n = archive["records"][pos]
                            points = [
                                add(table[s][m - 1][pos][0], unit + n[s] * fee)
                                for s in [0, 1]
                            ]
                            cols.append((pos - 1, mm(points)[0]))
                        opt, t = mm([q for _, q in cols], -1)
                        adaptive.append([opt, [cols[j][0] for j in t]])
                    price = mm([column[0] for column in adaptive])[0]
                    row[tag] = [
                        before,
                        best,
                        [after[j][0] for j in ties],
                        price,
                        adaptive,
                    ]
                lines[key] = row
            signals.append(
                dict(masks=masks, joint=baseline, known=perfect, menus=lines)
            )
        out.append(
            dict(
                segment=segment,
                signals=signals,
                choices=[[[r[1] for r in z] for z in groups] for groups in table],
            )
        )
    assert [list(r["signals"][0]["joint"]) for r in out] == [
        r["before"] for r in get("phase")["prices"]
    ]
    return out


def run(times, inputs):
    from . import stream
    from .common import XXVI

    started = perf_counter()
    clocks, cases, windows = source()
    saved = get("phase")
    legacy = get("phase", XXVI)
    for k, data in (
        ("probe", last.probe(windows)),
        ("cutoff", last.cutoff(legacy, windows)),
        ("prices", last.conditional(legacy, clocks)),
    ):
        assert json.loads(json.dumps(data)) == saved[k]
    times["legacy"] = perf_counter() - started
    started = perf_counter()
    with TemporaryDirectory(prefix="xxviii-math-") as tmp:
        target = Path(tmp) / "inputs"
        exe = Path(tmp) / "query"
        queries(target, clocks, cases, windows)
        check_output(
            [
                "g++",
                "-march=native",
                "-O3",
                "-std=c++17",
                str(HERE / "phase.cpp"),
                "-o",
                str(exe),
            ]
        )
        with target.open() as f:
            lines = check_output([exe], stdin=f, text=True).splitlines()
    times["orders"] = perf_counter() - started
    started = perf_counter()
    orders = [
        certified(list(map(int, line.split())), cases, clocks, windows)
        for line in lines
    ]
    assert len(orders) == 1890
    times["certificates"] = perf_counter() - started
    started = perf_counter()
    observed = readers(windows)
    outcomes = policies(observed, orders, clocks)
    times["probes"] = perf_counter() - started
    return dict(
        orders=orders,
        observed=observed,
        outcomes=outcomes,
        old=saved["prices"],
        limit=saved["cutoff"],
        stream=stream.run(times, clocks),
    )
