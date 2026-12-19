"""Look for smaller nonrectangular direction ideals with two free positions."""

from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..eighteen.wires import count, partition, w
from ..nine.matrix import build


def certificate(params, seeds, b):
    shapes = [seeds[t] for t in params]
    parts = [partition(h) for h in shapes]
    types = [(*t, 1) for t in params]
    d = w.layer_data(types)
    flow = w.mixed(types, b, d)
    cells = {"".join(map(str, k[-2:])): count(p, b)[:2] for k, p in d.items()}
    s = flow["box"]
    for v in cells.values():
        v.append(v[0] - s * v[1])
    if w.price(parts, b) != flow["price"] or flow["price"] <= s:
        raise ArithmeticError("ideal")
    # Independent factorization through every marked cut of the copy order.
    checks = 0
    for i in range(1, len(types)):
        for a, p in w.layer_data(types[:i]).items():
            for z, q in w.layer_data(types[i:]).items():
                if w.multiply(p, q) != d[a + z]:
                    raise ArithmeticError("graft")
                checks += 1
    return dict(params=params, shapes=shapes, b=b, cells=cells, flow=flow, checks=checks)


def run(times, inputs):
    seeds = {}
    for (m, r), h in w.profiles().items():
        if m > 1:
            seeds.setdefault(w.profile(partition(h)), h)
    fixed = sorted((c, r) for c, r, k in seeds if not k)
    with TemporaryDirectory() as d:
        raw = check_output(
            [build(d, "wires", Path(__file__).parent)],
            input="".join(f"{c} {r}\n" for c, r in fixed),
            text=True,
        )
    records = [list(map(int, line.split())) for line in raw.splitlines()]
    if any(v[1] != comb(len(fixed) + v[0] - 3, v[0] - 2) for v in records):
        raise ArithmeticError("background census")
    hit = next((v for v in records if len(v) > 2), None)
    if hit:
        n, t, b, x, y, *ids = hit
        params = [(*fixed[i], 0) for i in ids] + [(18, 17, x), (18, 17, y)]
    else:
        from ..eighteen.wires import BACKGROUNDS

        b = 13
        params = [(c, min(c, 26), 0) for c in BACKGROUNDS[0]] + [(18, 17, 4), (18, 17, 9)]
    return dict(fixed=fixed, records=records, example=certificate(params, seeds, b))
