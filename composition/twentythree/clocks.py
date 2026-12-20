"""Seven XI samples, with two distinct hard decisions at a shared noise level."""

import json
from pathlib import Path
from subprocess import check_output

from ..campaign22 import ARCHIVE
from ..twentytwo import recovery as old

w = old.w
SCALE = 10**54


def data():
    archive = json.loads((ARCHIVE / "wires.json").read_text())["extra"][0]["winners"][0]
    bg = [1]
    for c, r, k in archive["params"][:-3]:
        assert k == 0
        bg = w.convolution(bg, [1, r - 1, c - r])
    cells = []
    for i in range(8):
        cell = [1]
        for j, (c, r, k) in enumerate(archive["params"][-3:]):
            cell = w.convolution(cell, [0, k, 0] if i >> j & 1 else [1, r - 1, c - r])
        q = w.convolution(bg, cell)
        assert [sum(q), sum(q[:15])] == archive["cells"][i]
        cells.append(cell)
    ideals = [i for i, *_ in archive["ideals"]]
    return bg, cells, ideals


def decide(bg, cells, ideals):
    demand = [sum(bg) * sum(r) for r in cells]
    caps = [sum(w.convolution(bg, r)[:15]) for r in cells]
    allcuts = []
    for shape in ideals:
        d = sum(demand[j] for j in shape)
        c = sum(caps[j] for j in shape)
        allcuts.append([shape, d, c, w.ceil_ratio(d, c)])
    return dict(cuts=allcuts, price=max(r[-1] for r in allcuts))


def alternatives(bg, cells, ideals):
    for degree in range(1, 7):
        for start in range(7 - degree):
            for sign in [1, -1]:
                poly = (
                    [0] * start
                    + [sign * x for x in w.power([1, -1], degree)]
                    + [0] * (6 - start - degree)
                )
                v = [x + y for x, y in zip(cells[0], poly)]
                if min(v) < 0:
                    continue
                rival = decide(bg, [v] + cells[1:], ideals)
                if rival["price"] == 2:
                    yield start, degree, sign, poly, rival


def prices(bg, solution, operator):
    rows = []
    for s in (solution["price"] - 1, solution["price"]):
        coeff = [0] * 6 + [sum(bg)]
        for i, k in enumerate(bg[:15]):
            coeff[min(6, 14 - i)] -= s * k
        bounds = [
            [sum(c * r[t ^ (c < 0)] for c, r in zip(coeff, col)) for t in (0, 1)]
            for col in zip(*operator)
        ]
        gain = sum(max(map(abs, u)) for u in bounds)
        margins = [(d - s * cap, len(shape)) for shape, d, cap, _ in solution["cuts"]]
        if s == solution["price"]:
            cert = min((-v * SCALE**2 - 1) // (k * gain) for v, k in margins)
        else:
            cert = max((v * SCALE**2 - 1) // (k * gain) for v, k in margins)
        assert cert > 0
        rows.append([s, bounds, cert])
    return rows


def run(times, inputs):
    bg, cells, ideals = data()
    variants = list(alternatives(bg, cells, ideals))
    assert variants
    request = json.dumps([bg, cells, [v[3] for v in variants]])
    source = Path(__file__).with_suffix(".sage")
    impl = f"exec(open({str(source)!r}).read(), {{'__file__': {str(source)!r}}})"
    results = json.loads(check_output(["sage", "-c", impl], input=request, text=True))
    for model in results:
        choice = model["closest"]
        model["alternative"] = variants[choice]

        # Independent replay of the archived prefix operator, including
        # arbitrary measurement errors at the chosen decimal scale.
        def replay(hist):
            readings = [
                [sum(a * r[t] for a, r in zip(hist, row)) for t in (0, 1)]
                for row in model["K"]
            ]
            error = SCALE // 10 ** model["places"]
            history = []
            for j, row in enumerate(model["T"]):
                lo = r = 0
                for coeff, (a, b) in zip(row, readings):
                    corners = [v * u for v in coeff for u in (a - error, b + error)]
                    lo += min(corners)
                    r += max(corners)
                z = sum(hist[: j + 1]) * SCALE**2
                assert z - SCALE**2 // 2 < lo <= z <= r < z + SCALE**2 // 2
                history.append((lo + r + SCALE**2) // (2 * SCALE**2))
            return [readings, history]

        alt = [x + y for x, y in zip(cells[0], variants[choice][3])]
        model["replay"] = [replay(r) for r in cells + [alt]]
        model["decisions"] = [
            prices(bg, p, model["T"])
            for p in (decide(bg, cells, ideals), variants[choice][-1])
        ]
    return dict(
        scale=SCALE,
        bg=bg,
        cells=cells,
        base=decide(bg, cells, ideals),
        variants=[v[:4] for v in variants],
        models=results,
    )
