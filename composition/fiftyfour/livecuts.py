"""Minimum one-pass memory for fixed Jones arithmetic graphs and two inputs."""

import json
from pathlib import Path
from string import ascii_lowercase

from .. import jones_degree as jd
from .. import residuals
from ..fiftythree.atlas import cubic, memory, program, quadratic, quartic
from ._live import boundaries, cut, impossible

LIFTS = {
    "30": "D12",
    "28": "D8",
    "26": "D6",
    "25": "D5",
    "24": "D4",
    "23": "D3",
    "16": "D2",
    "21": "quartic",
    "22": "cubic",
    "15": "quadratic",
    "31": "rho1",
    "32": "rho17",
}


def build(k):
    if k.startswith("D"):
        return jd.lift(int(k[1:]))
    if k.startswith("rho"):
        return jd.lift(8, int(k[3:]))
    return {"quartic": quartic, "cubic": cubic, "quadratic": quadratic}[k]()


def instance(cfg, small, retain):
    graph, readouts, aux = cfg
    env = dict(zip(ascii_lowercase, residuals.almost(small), strict=True))
    values = graph.run(env)
    assert tuple(values[i] for i in readouts) == residuals.constraints(
        tuple(env.values())
    )
    parents = [set() if op == "load" else set(args) for op, *args in graph.nodes]
    end = set(readouts + (aux if retain else []))
    w = [1 + max(1, abs(int(x)).bit_length()) for x in values]
    return parents, end, w, env


def trace(pre, end, w, order):
    z = list(boundaries(pre, end, order))
    price = [sum(w[j] for j in v) for v in z]
    peak = max(price)
    i = price.index(peak)
    return [peak, max(map(len, z)), i, order[i], sorted(z[i])]


def verify(data):
    out = []
    for code, k in LIFTS.items():
        g = program(*build(k))
        for small in (True, False):
            for retain in (False, True):
                if retain and not g[2]:
                    continue
                pre, end, w, env = instance(g, small, retain)
                key = code + str(int(small)) + str(int(retain))
                m, order, fails = data[key]
                actual = trace(pre, end, w, order)
                assert actual[0] == m
                printed = trace(pre, end, w, range(len(w)))
                assert printed[:2] == memory(g[0], list(end), env)[1:3][::-1]
                tested = []
                for i, b, c in fails:
                    assert 0 <= i < len(w)
                    assert len({i, *b, *c}) == 1 + len(b) + len(c)
                    v, A, *_ = cut(pre, end, w, i, b, c)
                    assert v >= m and A is not None
                    tested.append(v)
                assert impossible(pre, [[0, *q] for q in fails])
                other = instance(g, not small, retain)[2]
                out.append(
                    [
                        key,
                        k,
                        small,
                        retain,
                        len(w),
                        printed[0],
                        m,
                        len(fails),
                        min(tested),
                        actual[1:],
                        trace(pre, end, other, order)[0],
                    ]
                )
    assert len(out) == len(data)
    return out


def same_order(records, singles):
    """Cover both metrics by actual schedules and forbidden neighboring rectangles."""
    out = []
    assert set(records) == {"150", "151", "160", "161"}
    for key, (pts, corners) in records.items():
        name = LIFTS[key[:2]]
        keep = key[2] == "1"
        graph = program(*build(name))
        parents, end, w, _ = instance(graph, False, keep)
        small = instance(graph, True, keep)[2]
        X, Y = (singles[key[:2] + str(j) + key[2]][0] for j in (0, 1))
        assert pts[0][0] == X and pts[-1][1] == Y
        assert len(pts) == len(corners) + 1
        for x, y, order in pts:
            assert x == trace(parents, end, w, order)[0]
            assert y == trace(parents, end, small, order)[0]
        checked = []
        for (x, y, _), (p, q, _), (h, t, rules) in zip(
            pts[:-1], pts[1:], corners, strict=True
        ):
            assert p > x and q < y and (h, t) == (p - 1, y - 1)
            for (a, b), i, B, C in rules:
                assert a >= 0 and b >= 0 and a + b > 0
                assert len({i, *B, *C}) == 1 + len(B) + len(C)
                weights = [u * a + v * b for u, v in zip(w, small, strict=True)]
                value, chosen, *_ = cut(parents, end, weights, i, B, C)
                assert value > a * h + b * t and chosen is not None
            assert impossible(parents, rules)
            checked.append([h, t, len(rules), sorted({tuple(v[0]) for v in rules})])
        out.append([key, name, keep, [[x, y] for x, y, _ in pts], checked])
    return out


def run(times, inputs):
    data = json.loads(Path(__file__).with_name("_livecuts.json").read_text())
    rows = verify(data)
    return {
        "columns": [
            "certificate",
            "lift",
            "small",
            "keep_aux",
            "nodes",
            "printed",
            "optimal",
            "exclusions",
            "minimum_cut",
            "values_and_first_peak",
            "opposite_input_same_order",
        ],
        "rows": rows,
        "joint_large_small": same_order(
            json.loads(Path(__file__).with_name("_jointcuts.json").read_text()), data
        ),
    }
