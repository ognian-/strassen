"""Rejoin integer leaves to full orders and charge one rebuild after disclosure."""

import json
from collections import Counter
from math import factorial
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build
from ..twentyfive.representations import LETTERS, TESTS, batch, optimize, price
from .common import HERE, get
from .last import payload
from .representations import tables


def replay(letters, info, w, i):
    assert len(w) == 10 and w[i + 1] == 0
    answers = {}
    switches = []
    for n in (0, 1):
        a, b = [
            Counter(x for x in range(256) if x.bit_count() % 2 == s)
            + Counter(dict(zip(LETTERS, w, strict=True)))
            + Counter({1 << i: n})
            for s in (0, 1)
        ]
        for m in (2, 3):
            x, y, z = [optimize(info, m, r) for r in (a, b, a + b)]
            answers[f"{m}/{n}"] = [x, y, z, z[0] - x[0] - y[0]]
        for k, r in enumerate((a, b)):
            data = batch([letters[h] for h in r.elements()])
            ones = dict.fromkeys(range(r.total()), 1)
            for m in (2, 3):
                bill, order, count = answers[f"{m}/{n}"][k]
                assert price(data, m, ones, order) == bill
                if n:
                    _, prior, ties = answers[f"{m}/0"][2]
                    prefix = prior[: prior.index(10) + 1]
                    # If there are other optimal prefixes, this threshold
                    # prices just the declared initial order.
                    fixed = price(data, m, ones, prior)
                    assert fixed >= bill
                    switches.append(
                        [
                            k,
                            m,
                            fixed - bill,
                            ties == factorial(14 - len(prefix)),
                            ties,
                            count,
                        ]
                    )
    ok = all(answers[f"{m}/0"][-1] == 0 < answers[f"{m}/1"][-1] for m in (2, 3))
    return [w, ok, answers], switches


def control(exe, data, w, results):
    def prefix(key, side):
        q = results[key][side][1]
        return [TESTS.index(x) for x in q[: q.index(10)]]

    paths = [prefix("2/1", 1), prefix("2/1", 0), prefix("2/0", 2), prefix("3/1", 1)]
    lines = payload(
        sum(w), 5, -1, data + "\n" + " ".join(map(str, w)), [[q] for q in paths]
    )
    result = check_output([exe], input="\n".join(lines), text=True)
    rows = [list(map(int, r.split())) for r in result.splitlines()]
    assert rows[0] == [1] * 4 and rows[1] == [1, *w] and rows[-1][-1] == 0
    return rows


def gaps(law):
    out = []
    for j in range(8):

        def difference(mask):
            a = law[11 * mask + j]
            b = law[11 * (mask | 1 << j) + 10]
            return a[0] - a[1] + b[0] - b[1]

        values = [difference(255 ^ (1 << j) | k) for k in (0, 256, 512)]
        assert len(set(values)) == 1 and values[0] > 0
        out.append(values[0])
    return out


def run(times, inputs):
    letters, info, laws = tables()
    assert info[0][10] == (1 << 257) - 1
    data = "\n".join(" ".join(map(str, t)) for l in laws for t in l)
    old = get("equality")["trials"]
    controls = []
    with TemporaryDirectory() as d:
        exe = build(d, "joint_orders", HERE)
        for w, valid, result in old:
            t, fees = replay(letters, info, w, 5)
            assert valid and json.loads(json.dumps(t)) == [w, valid, result]
            controls.append([t, fees, control(exe, data, w, result)])
    trials = []
    v = get("finish", inputs)
    for row in v["results"]:
        for w in row["counts"]:
            t, fees = replay(letters, info, w, row["edit"])
            assert t[1]
            trials.append([row["edit"], t, fees])
    return dict(gaps=list(map(gaps, laws)), controls=controls, trials=trials)
