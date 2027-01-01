"""Transfer the three pilot comparisons to the whole leaf and price a new bit."""

import argparse
import json
import subprocess
from collections import Counter
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour.namepolicies import axes, subsets, unrank
from ..sixty import movement_switch as prior


def prepare(guide):
    table = prior.read("stopwork")
    control = table["prices"][1][2][-1]
    assert control[2:6] == [41, 16, 34, [12, 14, 15, 3]]
    K, Y = prior.board(table)
    assert len(K) == 116820 and np.bincount(Y).tolist() == [r[0] for r in control[6]]
    pick = K[Y == 1]
    assert len(pick) == 5886 and pick[0] == 1653
    labels = table["names"]
    menu = [labels[14]]
    for x, y in guide["screen"]:
        v = prior.LABELS.copy()
        v[x - 50], v[y - 50] = v[y - 50], v[x - 50]
        menu.append(v)
    menu.extend(v for _, v, _ in guide["extremes"])
    assert len(menu) == 13 and all(sorted(v) == list(range(50, 67)) for v in menu)
    return table, menu, pick


def compare(guide, table, menu, pick, X):
    base = prior.read("movement_walk", 60)
    old = prior.read("movement_walk", 58)
    first, _, third, fourth = [v[0] for v in old["charges"]]
    original, service, policy, _ = base["base"]
    assert policy == [0, 1, 1, 1]
    fixed = [table["names"][j] for j in [12, 15, 3]]
    assert len({tuple(v) for v in fixed}) == 3 and not any(v in fixed for v in menu)
    other = (
        2 * 116820
        + first[0]
        + sum(third[:2])
        + sum(fourth[:2])
        + 1000 * sum(service)
        + 3 * 48
    )
    assert [
        first[i + 2] + third[i + 4] + fourth[i + 4] + base["charges"][0][i + 4]
        for i in range(2)
    ] == service
    total = X[:, :, 1:].sum(axis=0).tolist()
    assert total[0] == base["charges"][0]
    for j, item in enumerate(prior.read("movement_switch", 60)["full"], 1):
        assert menu[j] == item["labels"] and total[j] == item["charges"]
    W = X[:, :, 1:3].sum(2)
    D = X[:, :, 5:] - X[:, 0:1, 5:]
    safe = (D == 0).all(2)
    active = np.isin(pick, base["damage"])
    assert active.sum() == 24 and np.all(safe[active])
    assert W[active, -2:].sum(0).tolist() == [r[0] for r in guide["extremes"]]
    prices = []
    for j, v in enumerate(menu):
        t = total[j]
        raw = D[:, j]
        delta = raw.sum(0).tolist()
        bill = other + sum(t[:2]) + 1000 * sum(delta) + 48
        different = pick[~safe[:, j]]
        first_hit = []
        if different.size:
            z = int(np.nonzero(~safe[:, j])[0][0])
            first_hit = [X[z, 0].tolist(), X[z, j].tolist()]
        hist = sorted(Counter(map(tuple, raw.tolist())).items())
        prices.append(
            {
                "labels": v,
                "charges": t,
                "delta": delta,
                "hist": hist,
                "first": first_hit,
                "bill": bill,
                "gain": original - bill,
            }
        )
    assert prices[0]["gain"] == 0 and prices[2]["gain"] == 23685

    # Compare one extra reading with an unrestricted choice using full tuple identity.
    best = np.where(safe, W, 10**9).min(1)
    oracle = int(best.sum())
    assert np.all(best <= W[:, 0])
    records = []
    tuples = np.array([unrank(int(i)) for i in pick])
    labels = {tuple(v): j for j, v in enumerate(menu)}
    assert table["readings"][0] is None
    for index, (axis, s) in enumerate(table["readings"][1:], 1):
        yes = np.array([tuple(s) in subsets(u) for u in axes()[axis]])[tuples[:, axis]]
        n = int(yes.sum())
        if not 0 < n < len(yes):
            continue
        sizes = [len(yes) - n, n]
        groups = (~yes, yes)
        work = [W[a].sum(0).tolist() for a in groups]
        obey = [safe[a].all(0).tolist() for a in groups]
        paid = [D[a].sum(0).tolist() for a in groups]
        choices = []
        for x, y in product(sorted(labels.values()), repeat=2):
            dx, dy = paid[0][x], paid[1][y]
            if any(a + b for a, b in zip(dx, dy, strict=True)):
                continue
            add = work[0][x] + work[1][y]
            price = other + add + len(yes) + 48 * (1 + (x != y))
            exact = obey[0][x] and obey[1][y]
            choices.append([price, x, y, add, int(exact)])
        records.append(
            [index, sizes, len(choices), min(choices), min(r for r in choices if r[-1])]
        )
    assert all(r[0] not in [41, 16] for r in records)
    fixed_exact = min([r["bill"], j] for j, r in enumerate(prices) if not r["first"])
    fixed_total = min(
        [r["bill"], j] for j, r in enumerate(prices) if r["delta"] == [0, 0]
    )
    return {
        "prices": prices,
        "common": other,
        "oracle_work": oracle,
        "oracle_lower": oracle + other + 48,
        "fixed": [fixed_total, fixed_exact],
        "questions": records,
        "best": [min([r[k], r[0]] for r in records) for k in (3, 4)],
    }


def compile_source(exe):
    cpp = Path(__file__).parents[1] / "fiftysix/stopwalk.cpp"
    subprocess.run(
        ["g++", "-std=c++20", "-O3", "-march=native", cpp, "-o", exe], check=True
    )


def run():
    guide = prior.read("movement_guard", 61)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "leaf"
        compile_source(exe)
        table, menu, pick = prepare(guide)
        X = prior.measure(exe, pick, menu)
        return compare(guide, table, menu, pick, X)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
