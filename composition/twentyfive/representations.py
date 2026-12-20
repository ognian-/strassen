"""Unscaled histories and necessary prefix inequalities in the compact alphabet."""

from collections import Counter
from subprocess import check_output
from tempfile import TemporaryDirectory
from ..nine.matrix import build
from ..twentyfour.common_order import batch, row, optimize, j, price
from .common import get, HERE

TESTS = [1, 2, 7, 9, 11, 12, 13, 0, 4, 5, 10]
LETTERS = [0, 1, 2, 4, 8, 16, 32, 64, 128, 256]


def costs(data):
    flags, work = data[:2]
    fail = j.failures(flags, 257)
    assert fail[:256] == [
        1024 + sum(1 << TESTS[i] for i in j.indices(x)) for x in range(256)
    ]
    assert set(j.indices(fail[256])) == {4, 5, 10, 12}
    for mask in range(1024):
        previous = sum(1 << TESTS[i] for i in j.indices(mask))
        paid = 0
        for i in j.indices(previous):
            paid |= work[i]
        for x in TESTS:
            ids = list(j.indices(work[x] & ~paid))
            t = [
                0 if f & previous else sum(data[3][i][u] for u in ids)
                for i, f in enumerate(fail)
            ]
            a, b = [
                sum(t[i] for i in range(256) if i.bit_count() % 2 == s) for s in (0, 1)
            ]
            if (
                (mask & 255).bit_count() < 7
                or (mask & 255).bit_count() == 7
                and x in (4, 5, 10)
            ):
                assert a == b
            yield [a, b, *[t[i] for i in LETTERS]]


def full(letters, info, weights):
    result = {}
    for n in (0, 1):
        a, b = [
            Counter(i for i in range(256) if i.bit_count() % 2 == s)
            + weights
            + Counter({32: n})
            for s in (0, 1)
        ]
        for m in (2, 3):
            x, y, z = [optimize(info, m, w) for w in (a, b, a + b)]
            result[f"{m}/{n}"] = [x, y, z, z[0] - x[0] - y[0]]
        for k, r in enumerate((a, b)):
            data = batch([letters[h] for h in r.elements()])
            for m in (2, 3):
                bill, order, _ = result[f"{m}/{n}"][k]
                assert price(data, m, dict.fromkeys(range(r.total()), 1), order) == bill
    return result


def run(times, inputs):
    panel = get("common_order")["compact"]
    letters = [row(i) for i in range(256)] + [panel["extra"]]
    info = batch(letters)
    with TemporaryDirectory() as d:
        exe = build(d, "prefix", HERE)
        raw = check_output(
            [exe],
            input="".join(" ".join(map(str, r)) + "\n" for r in costs(info)),
            text=True,
        )
    rows = [list(map(int, t.split())) for t in raw.splitlines()]
    bounds = rows[:2]
    menu = sorted(set(map(tuple, rows[2:])))
    controls = full(letters, info, Counter(dict(panel["base"])))
    assert all(
        controls[f"{m}/{j}"] == v
        for m, t in panel["results"].items()
        for j, v in enumerate(t)
    )
    trials = []
    for n, *w in menu:
        assert sum(w) == n and w[6] == 0
        result = full(letters, info, Counter(dict(zip(LETTERS, w))))
        trials.append([n, w, result])
        if all(result[f"{m}/1"][-1] > 0 and result[f"{m}/0"][-1] == 0 for m in (2, 3)):
            break
    return dict(bounds=bounds, menu=menu, trials=trials, controls=controls)
