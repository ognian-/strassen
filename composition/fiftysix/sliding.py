"""Two six-bit readings in one rational frame, and the obstruction at seven."""

import json
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, product

from ..lvi_pilot.transport import E, add, dot, mul, scale
from .anglesweep import SCALE, certify, degree

REQUIRES = ("physicalodd",)
W = (0, 5, 1, 6, 3, 2, 1, 1)
D = dot(W, W)
H = [tuple(D * u - 2 * W[j] * q for u, q in zip(x, W)) for j, x in enumerate(E)]
HIGH = Q(17, 64)
EPS = Q(1, 2**21)


def form(a, b, c):
    return dot(mul(a, b), c)


@cache
def alpha(k, bits):
    # v_i = 8 H_7/3D + (-1)^b H_i/D, where H/D is one reflection.
    u = [
        add(scale(8, H[7]), scale(3 * (-1) ** b, H[k + i])) for i, b in enumerate(bits)
    ]
    assert [[dot(a, b) for a in u] for b in u] == [
        [D * D * (64 + 9 * (i == j)) for i in range(3)] for j in range(3)
    ]
    p = Q(form(*u), (3 * D) ** 3)
    return (Q(67, 3) - p * p) / 80


def six(slide):
    words = list(product(range(2), repeat=6))
    indexes = (0, 1, 2, 3) if slide else (0, 3)
    proof = []
    for bits in words:
        phases = [alpha(k + 1, bits[k : k + 3]) for k in indexes]
        trial = certify(phases, EPS, 500)
        if trial is None:
            raise ValueError([bits, slide, phases])
        proof.append(trial)
    visible = [i for i, p in enumerate(proof) if p[0]]
    assert degree(visible, 6) == (-1 if slide else 1)
    return visible, proof


def sliding(n):
    return [tuple(1 + (j + i) % n for j in range(3)) for i in range(n)]


def signed(trips, frame):
    forms = [form(*(frame[i] for i in t)) for t in trips]
    assert all(forms)
    masks = [sum(1 << (j - 1) for j in s) for s in trips]
    # Normalize by known signed calibration in each window.
    visible = []
    for w in range(128):
        phases = [HIGH if (w & mask).bit_count() % 2 == 0 else Q(0) for mask in masks]
        verdict = certify(phases, EPS)
        assert verdict and verdict[0] == int(all(phases))
        if verdict[0]:
            visible.append(w)
    spans = {0}
    steps = []
    for m in masks:
        spans.update({w ^ m for w in spans})
        steps.append([len(spans), 127 in spans])
    diff = degree(visible, 7)
    assert diff == -128 // len(spans) and steps[-1][1]
    return {
        "visits": trips,
        "forms": forms,
        "spans": steps,
        "visible": visible,
        "difference": diff,
    }


def populations(m, block, tests):
    from ._oriented import board, rotate

    n = 2 * m
    _masks, store, orbit, reps, _pairs = board(m)
    cuts = {}
    answer = []
    for a, data in block["bands"].items():
        for key, banks in data["labels"].items():
            labels = dict(banks)
            for j in data["table"][key]["attained"]:
                column = store[:, j]
                if j not in cuts:
                    cuts[j] = next(
                        s
                        for s in combinations(range(n), m)
                        if abs(column[sum(1 << i for i in s)]) == 1
                    )
                sites = cuts[j]
                q = int(column[sum(1 << i for i in sites)])
                row = []
                for x in reps:
                    k = int(column[x])
                    if not k:
                        continue
                    bank = labels[int(x)][: abs(k)]
                    assert len(bank) == abs(k)
                    for r, i, w in bank:
                        assert orbit[w] == x and int(a) <= r and i >= 1
                        for z in range(n):
                            t = rotate(w, n, z)
                            code = sum(
                                ((t >> s) & 1) << i
                                for i, s in enumerate(
                                    reversed(sites) if m == 6 else sites
                                )
                            )
                            row.append((int(k > 0), code))
                counts = []
                for vis in tests:
                    pair = [
                        sum(b == k and code in vis for b, code in row) for k in [0, 1]
                    ]
                    assert pair[1] - pair[0] == q * degree(vis, m)
                    counts.append(pair)
                answer.append([a, key, j, sites, q, len(row), counts])
    assert answer
    return answer


def run(times, inputs):
    records = json.loads((inputs / "physicalodd.json").read_text())
    separate, p1 = six(False)
    slide, p2 = six(True)
    star = signed([(1, 2, 3), (1, 4, 5), (1, 6, 7)], E)
    cycle = signed(sliding(7), H)
    assert len(cycle["visible"]) == 1
    return {
        "eps": str(EPS),
        "scale": SCALE,
        "six": [separate, slide],
        "witnesses": [p1, p2],
        "star": star,
        "cycle": cycle,
        "addresses": [
            populations(6, records["12"], [separate, slide]),
            populations(7, records["14"], [star["visible"], cycle["visible"]]),
        ],
    }
