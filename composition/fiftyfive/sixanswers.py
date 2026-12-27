"""Exact service frontier and coefficient prices for six backup answers."""

import json
from collections import defaultdict
from contextlib import contextmanager
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np

from ..fiftyfour import _addresses as ad
from ..fiftyfour import backup, service


@contextmanager
def build(name):
    with TemporaryDirectory() as d:
        path = Path(d) / name
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-Wall",
                "-Wextra",
                Path(__file__).with_name(name + ".cpp"),
                "-o",
                path,
            ]
        )
        yield path


def raw(base, masks, R):
    C = R[masks]
    columns = np.argsort(np.sum(C % 2, axis=0), kind="stable")
    physical = sum(((masks >> k) & 1) << i for i, k in enumerate(base))
    data = np.column_stack([physical, np.abs(C[:, columns])])
    with build("_sixanswers") as solver:
        s = check_output(
            [solver],
            input="\n".join(" ".join(map(str, row)) for row in data),
            text=True,
        )
    return s


def price(R, groups):
    with build("_readcap") as tool:
        data = "\n".join(
            " ".join(map(str, [len(rows), *R[rows].ravel()])) for rows in groups
        )
        lines = iter(check_output([tool], input=data, text=True).splitlines())
    out = []
    for group in groups:
        caps = {}
        for name in ("backup", "all", "single"):
            row = list(map(int, next(lines).split()))
            assert row[-3:-1] == [0, -1]
            caps[name] = row[:-2]
        caps["least"] = max(len(caps["single"]), len(caps["all"]))
        out.append(caps)
    assert next(lines, None) is None
    return out


def three(base, masks):
    # Three ordinary pair checks suffice for the unrestricted price.
    words = []
    groups = []
    for i in range(0, 6, 2):
        group = masks[i : i + 2]
        sig, patterns = service.views(tuple(group), 7)
        word = min(
            (
                backup.swaps(base, O)
                for O in service.realize(base, sig, patterns, False)
            ),
            key=lambda w: (len(w), w),
        )
        base = ad.permute(base, word)
        words.append(word)
        groups.append(group)
    return [sum(map(len, words)), words, groups]


def finish(s, base, masks, R):
    buckets = defaultdict(list)
    hist = {}
    for line in s.splitlines():
        tag, *data = line.split()
        a, b, *ids = map(int, data)
        if tag == "summary":
            summary = [a, b, ids]
        elif tag == "hist":
            hist[a] = b
        else:
            assert tag == "winner"
            buckets[a, b].append(sorted(int(masks[i]) for i in ids))
    assert min(hist) == 3 and hist[3] == 1
    assert summary[1] == sum(map(len, buckets.values()))
    first = three(base, [int(masks[i]) for i in [468, 1439, 929, 924, 1021, 223]])
    assert backup.prove(7, R, base, first) == 3
    runs = [[3, first]]
    limit = 200
    for (fee, cost), choices in sorted(buckets.items()):
        if cost >= limit:
            continue
        limit = cost
        for rows in sorted(choices):
            plan = service.paths(7, base, rows)[2]
            assert plan and plan[0] == cost
            assert backup.prove(7, R, base, plan) == fee
            runs.append([fee, list(plan)])
    archive = (
        Path(__file__).resolve().parents[2]
        / "artifacts"
        / "campaign54"
        / "service.json"
    )
    old = json.loads(archive.read_text())
    controls = old["frontier"] + [[0, old["unit"]["plan"]]]
    for fee, plan in controls:
        assert backup.prove(7, R, base, plan) == fee
    prices = price(
        R, [[m for group in plan[2] for m in group] for _, plan in runs + controls]
    )
    for row, caps in zip(runs + controls, prices, strict=True):
        row.append(caps)
    deadlines = []
    for deadline in sorted({p[0] for _, p, _ in runs[1:]}):
        # Break movement ties by price. Also give the cap with
        # individual service relaxed on the same minimum-fee menus.
        available = [(h, c) for h, p, c in runs[1:] if p[0] <= deadline]
        fee = min(h for h, _ in available)
        efficient = [c for h, c in available if h == fee]
        deadlines.append(
            [
                deadline,
                fee,
                min(c["least"] for c in efficient),
                min(len(c["all"]) for c in efficient),
            ]
        )
    return {
        "odd_covers": summary[0],
        "residual_visits": summary[2],
        "integral": sum(hist.values()),
        "service_histogram": sorted([k, v] for k, v in hist.items()),
        "unrestricted": runs[0],
        "nondominated": runs[1:],
        "deadline_fee_cap_and_relaxed_cap": deadlines,
        "controls": controls,
    }


def run(times, inputs):
    t = perf_counter()
    orders, answers = ad.route(7, ad.menu(7, "open"))
    R, _ = ad.inverse(7, answers)
    masks = ad.panel(7)[2][:1716]
    data = raw(orders[-1], masks, R)
    times["search"] = perf_counter() - t
    return finish(data, orders[-1], masks, R)
