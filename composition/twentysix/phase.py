"""Regret over continuous physical clock time by certified secant bounds."""

from collections import Counter
import json
from time import perf_counter
from math import factorial
from .common import get, XXIV
from ..twentyfive import phase as old

SCALE = 3570  # 70 * 51
LOW, HIGH = 49, 100  # denominator 70
INF = 7


def interval(a, x, y):
    # Signed linear form a[0]*x + a[1]*y.
    return [sum(r * v[i ^ (r < 0)] for r, v in zip(a, (x, y))) for i in [0, 1]]


def reduce(row, t):
    if t == INF:
        return (0, row[0], 0, 0)
    return old.reduced(row, t)


def secant(row, k, clocks):
    # Along each interval x and y decrease and 49 <= 70 dy/dx <= 100.
    # Return either an exact endpoint or an upper bound from two supports.
    a, b, c = row
    p = 70 * b + LOW * c
    greatest = HIGH if k < 6 else 50
    q = 70 * b + greatest * c
    if min(p, q) >= 0:
        return reduce(row, k), None
    if max(p, q) <= 0:
        return reduce(row, k + 1), None
    # a + b*x + c*y equals a + alpha*(y-H*x) + beta*(y-L*x),
    # The common denominator of -p and q is 70*(H-L), either 51 or 1.
    value = SCALE * a * clocks["scale"]
    for sign, m, t in [(-p, greatest, k + int(p < 0)), (q, LOW, k + int(q < 0))]:
        x, y = clocks["K"][t][1:3]
        value += interval([-sign * m, sign * 70], x, y)[1] * (51 // (greatest - LOW))
    return None, value


def extend(clocks):
    c = dict(clocks)
    S = c["scale"]
    data = c["K"]
    c["K"] = [
        [[S, S] for z in data[0]],
        *data[1:],
        [[S, S]] + [[0, 0] for z in data[0][1:]],
    ]
    for i, j in zip(c["K"], c["K"][1:]):
        x0, y0 = i[1:3]
        x1, y1 = j[1:3]
        assert 70 * (y0[0] - y1[1]) > LOW * (x0[1] - x1[0]) > 0
        assert 70 * (y0[1] - y1[0]) < HIGH * (x0[0] - x1[1])
    return c


def certify(forms, clocks, first, last):
    forms = sorted(set(forms))
    endpoints = [reduce(r, t) for r in forms for t in (first, last)]
    peak = old.maximum(endpoints, clocks)
    bound = peak["interval"][0]
    proposed = peak["polynomial"]
    tables = []
    for k in range(first, last):
        methods = Counter()
        margin = None
        tight = []
        for row in forms:
            pt, upper = secant(row, k, clocks)
            if pt == proposed:
                tight.append(row)
                continue
            if pt is not None:
                upper = SCALE * old.bounds(pt, clocks)[1]
                methods["endpoint"] += 1
            else:
                methods["both"] += 1
            gap = SCALE * bound - upper
            if gap <= 0:
                raise ValueError((row, k, gap, proposed))
            margin = gap if margin is None else min(gap, margin)
        tables.append(dict(k=k, margin=margin, counts=dict(methods), tight=tight))
    return dict(
        extrema=[first, last],
        peak=proposed,
        interval=peak["interval"],
        forms=len(forms),
        bounds=tables,
    )


def scenarios(data, ref, clocks):
    q, v = old.c.population(23023, 16)
    windows = [old.c.intervene(old.c.batch(q + v), 3, step) for step in range(2)]
    cases = []
    for step, a, b in ref["pairs"]:
        panel = data[str(step)]
        for order, charge in zip(panel["orders"], panel["charges"], strict=True):
            assert old.direct(windows[step], order) == charge
        for sign in old.SIGNS:
            w = old.prev.weight(a, b, *sign)
            cases.append((step, w, [old.old.plane(w, h) for h in panel["charges"]]))
    return cases, windows


def alternatives(cases, order, windows):
    costs = [old.direct(t, order) for t in windows]
    return [
        old.old.sub(old.old.plane(w, costs[step]), k) for step, w, q in cases for k in q
    ]


def program_forms(records, rows):
    return [
        [old.old.plane(old.prev.weight(a, b, *sig), r) for k, swap, r in rows]
        for a, b in records
        for sig in old.SIGNS
    ]


def program_minimal(forms, clocks, first, last):
    losses = [
        [old.old.sub(row[j], r) for row in forms for r in row]
        for j in range(len(forms[0]))
    ]
    lower = [
        old.maximum([reduce(r, t) for r in loss for t in [first, last]], clocks)[
            "polynomial"
        ]
        for loss in losses
    ]
    opt = old.maximum(lower, clocks, -1)
    certs = [certify(losses[j], clocks, first, last) for j in opt["ties"]]
    return dict(optimum=opt, lower=lower, certificates=certs)


def single(t, i):
    flags, work, z = t
    masks = [sum(((a >> (i + 16 * j)) & 1) << j for j in range(3)) for a in flags]
    return old.prev.p.prices_from_groups((masks, work, z[i::16]))


def frontier(windows):
    # Nondominated label-zero price pairs suffice at the limiting endpoint.
    x, y = [single(t, 0) for t in windows]
    states = [[(0, 0)]]
    for mask in range(1, 1 << 14):
        keep = []
        for a, b in sorted(
            {
                (x[i][mask ^ (1 << i)] + r, y[i][mask ^ (1 << i)] + s)
                for i in old.c.j.indices(mask)
                for r, s in states[mask ^ (1 << i)]
            }
        ):
            if not keep or keep[-1][1] > b:
                keep.append((a, b))
        states.append(keep)
    low = min(r for r, s in states[-1])
    other = min(s for r, s in states[-1])
    optimum = 9 * min(max(r - low, s - other) for r, s in states[-1])
    return dict(frontier=states[-1], optimum=optimum, labels=sum(map(len, states)))


def tail(cases, windows, clocks):
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from subprocess import check_output

    bound = frontier(windows)
    D = old.D
    S = clocks["scale"]
    band = max(sum(map(sum, z)) for flags, work, z in windows) * 9
    endpoint = bound["optimum"] * D
    with TemporaryDirectory() as d:
        path = Path(d) / "tail"
        check_output(
            [
                "g++",
                "-std=c++17",
                "-O3",
                Path(__file__).with_name("tail.cpp"),
                "-o",
                path,
            ]
        )
        inp = Path(d) / "data"
        with inp.open("w") as f:
            print(endpoint, band, file=f)
            for i in [0, 1]:
                print(i, 9 * D, *([0] * 15), file=f)
            x, y = [v[0] for v in clocks["K"][6][1:3]]
            assert 2 * 7071**2 < 10000**2
            assert all(D * a // S == D * b // S for a, b in clocks["K"][6][1:3])
            assert D * (x * 7071 // 10000) // S == D * clocks["K"][6][1][1] * 7071 // (
                S * 10000
            )
            for z in [y, x * 7071 // 10000]:
                for step, w, _ in cases:
                    factors = [D, D * x // S, D * z // S]
                    print(step, *[a * factors[k] for a, k in zip(w, old.DEG)], file=f)
            for t in windows:
                print(*t[0], file=f)
                costs = [single(t, i) for i in range(16)]
                for s in range(1 << 14):
                    for j in range(14):
                        if not s >> j & 1:
                            print(*(col[j][s] for col in costs), file=f)
        with inp.open() as f:
            lines = check_output([path], stdin=f, text=True).splitlines()
    rows = [list(map(int, r.split())) for r in lines]
    visits, origin, p, q = rows[-3]
    counts, safe = rows[-2:]
    assert counts == safe and origin == endpoint and max(p, q) + band < endpoint
    return dict(
        **bound,
        visits=visits,
        rounded=[origin, p, q],
        gap=[endpoint - a for a in [origin, p, q]],
        band=band,
        counts=counts,
        verified=safe,
        examples=rows[:-3],
        orders=sum(n * factorial(14 - d) for d, n in enumerate(counts)),
    )


SEGMENTS = [(0, 6), (0, 7), (6, 7)]


def solve_jones(cases, windows, clocks):
    # Reuse the fixed 140-row search, with unused trailing rows as padding.
    tests = []
    ranges = []
    spec = []
    for lo, hi in SEGMENTS:
        start = len(tests)
        for i in range(5):
            for step, w, _ in cases[4 * i : 4 * i + 4]:
                for t in (lo, hi):
                    tests.append((step, t, w, None, None))
            ranges.append((len(tests) - 8, len(tests)))
        ranges.append((start, start + 32))
        if lo != 6:
            ranges.append((start, start + 40))
        for a, b in ranges:
            if a >= start:
                spec.append((lo, hi, (a - start) // 2, (b - start) // 2))
    tests += tests[:20]
    band, out = old.query(tests, clocks, windows, ranges)
    assert [r[:2] for r in out] == ranges
    programs = []
    for (lo, hi, i, j), (_, _, rounded, steps, visits, cand) in zip(
        spec, out, strict=True
    ):
        keep = []
        for row in cand:
            path = row[:-1]
            assert row[-1] == rounded
            order = path + sorted(set(range(14)) - set(path))
            for step in {v[0] for v in cases[i:j]}:
                flags = windows[step][0]
                assert all(
                    any(flags[k] >> q & 1 for k in path)
                    or not any(x >> q & 1 for x in flags)
                    for q in range(48)
                )
            forms = alternatives(cases[i:j], order, windows)
            cert = certify(forms, clocks, lo, hi)
            a, b = cert["interval"]
            assert (
                (rounded - band) * clocks["scale"]
                <= old.D * a
                <= old.D * b
                <= (rounded + band) * clocks["scale"]
            )
            keep.append(dict(prefix=path, count=factorial(14 - len(path)), **cert))
        assert keep and all(q["peak"] == keep[0]["peak"] for q in keep)
        programs.append(
            dict(
                segment=[lo, hi],
                pairs=[i // 4, j // 4],
                rounded=rounded,
                visits=[steps, visits],
                programs=keep,
                count=sum(q["count"] for q in keep),
            )
        )
    return dict(band=band, families=programs)


def solve_walsh(p, clocks, n):
    groups = {}
    rows = p["bank"][:n]
    for pair in p["pairs"]:
        key = tuple(sorted(map(tuple, program_forms([pair], rows))))
        groups.setdefault(key, []).append(pair)

    def item(forms, records):
        return dict(
            pairs=records,
            results=[program_minimal(forms, clocks, i, j) for i, j in SEGMENTS],
        )

    return dict(
        per_group=[item(f, r) for f, r in groups.items()],
        pooled=item(program_forms(p["pairs"], rows), p["pairs"]),
    )


def run(times, inputs):
    phase = get("phase")
    controls = get("phase", XXIV)
    raw = get("clocks")
    clocks = extend(raw)
    t = perf_counter()
    # Deterministic arcs, signed endpoints, finite conflict classes and
    # every minimizer on the original samples.
    j = old.jones(controls["jones"], raw)
    w = old.programs(controls["walsh"], raw)
    assert json.loads(json.dumps(j)) == phase["jones"]
    assert json.loads(json.dumps(w)) == phase["walsh"]
    times["legacy"] = perf_counter() - t
    t = perf_counter()
    cases, windows = scenarios(controls["jones"], j, clocks)
    result = solve_jones(cases, windows, clocks)
    for r, s in zip(result["families"], j["solutions"]):
        assert len(r["programs"]) == 1 and r["programs"][0]["prefix"] == s["prefix"]
        assert r["programs"][0]["peak"] == s["regret"]["polynomial"]
    times["jones"] = perf_counter() - t
    t = perf_counter()
    joint = tail(cases, windows, clocks)
    times["two_window_tail"] = perf_counter() - t
    t = perf_counter()
    walsh = {k: solve_walsh(w, clocks, n) for k, n in [("legacy", 6), ("extended", 12)]}
    for key, p in walsh.items():
        for group in p["per_group"] + [p["pooled"]]:
            for pair in group["pairs"]:
                ref = (
                    w[key]["per_pair"][w["pairs"].index(pair)]
                    if group is not p["pooled"]
                    else w[key]["pooled"]
                )
                assert ref["regret"] == group["results"][0]["optimum"]
    times["walsh"] = perf_counter() - t
    return dict(
        times=phase["times"] + ["infinity"],
        scale=clocks["scale"],
        checks=j["controls"],
        segments=SEGMENTS,
        jones=result,
        tail=joint,
        walsh=walsh,
        conflicts=dict(
            jones=[q["conflicts"]["number"] for q in j["solutions"]],
            walsh=[w[key]["pooled"]["conflicts"]["number"] for key in walsh],
        ),
    )
