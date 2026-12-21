"""Combine optimal prefix candidates with the same counts before and after the edit."""

from concurrent.futures import ThreadPoolExecutor
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build
from .common import HERE, get
from .representations import tables


def menus(inputs, budget):
    for i, total, ix in get("strong", inputs):
        v = get("representations", inputs)[i]
        post = [
            [r[2:] for r in v["post"] if r[0] == s and r[1] <= budget] for s in (1, 0)
        ]
        post[1].extend(r[2:] for r in get("boundary", inputs)[i] if r[1] <= budget)
        pre = sorted(
            {
                tuple(r[2:])
                for r in v["pre"] + get("ceiling", inputs)[i]
                if r[1] <= budget
            }
        )
        yield i, [*post, pre, [r[1:] for r in ix if r[0] <= budget]]


def payload(budget, i, cap, data, sets):
    yield f"{budget} {i + 1} {cap}"
    yield data
    for v in sets:
        yield str(len(v))
        for p in v:
            yield " ".join(map(str, [len(p), *p]))


def solve(inputs, budget, cap):
    data = "\n".join(" ".join(map(str, t)) for l in tables()[2] for t in l)
    with TemporaryDirectory() as d:
        exe = build(d, "joint_orders", HERE)

        def one(task):
            i, sets = task
            txt = check_output(
                [exe], text=True, input="\n".join(payload(budget, i, cap, data, sets))
            )
            rows = [list(map(int, r.split())) for r in txt.splitlines()]
            return dict(
                edit=i,
                initial=list(map(len, sets)),
                filtered=rows[0],
                work=rows[-1],
                unresolved=[r[1:] for r in rows[1:-1] if not r[0]],
                counts=[r[1:] for r in rows[1:-1] if r[0]],
            )

        with ThreadPoolExecutor(4) as pool:
            return dict(
                budget=budget,
                cap=cap,
                results=list(pool.map(one, menus(inputs, budget))),
            )


def run(times, inputs):
    return solve(inputs, 80, 5000)
