"""Reconstruct every interrupted tuple by its original address, then exhaust it."""

from concurrent.futures import ThreadPoolExecutor
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build
from .ceiling import blind_source
from .common import HERE, get
from .equality import replay
from .last import payload
from .representations import compiled, prefix, scan, tables


def run(times, inputs):
    panel = get("finish", inputs)
    budget = panel["budget"]
    letters, info, laws = tables()
    data = "\n".join(" ".join(map(str, t)) for l in laws for t in l)
    with TemporaryDirectory() as d:
        blind = compiled(d, blind_source(budget + 1), "blind")
        odd = compiled(d, prefix(False, budget + 1), "odd")
        exe = build(d, "joint_orders", HERE)
        work = []
        for row in panel["results"]:
            if not row["unresolved"]:
                continue
            i = row["edit"]
            v = get("representations", inputs)[i]
            b = get("boundary", inputs)[i]
            pre = scan(blind, i, laws[0], True)
            extra = scan(odd, i, laws[1])
            sets = [
                [r[2:] for r in v["post"] if r[0] == s and r[1] <= budget]
                for s in (1, 0)
            ]
            sets[1].extend(r[2:] for r in b if r[1] <= budget)
            sets.append(
                sorted({tuple(r[2:]) for r in v["pre"] + pre if r[1] <= budget})
            )
            sets.append([r[2:] for r in extra if r[0] == 1])
            assert row["initial"] == list(map(len, sets))
            for ids in row["unresolved"]:
                work.append((i, ids, [t[j] for t, j in zip(sets, ids, strict=True)]))

        def one(task):
            i, ids, paths = task
            txt = check_output(
                [exe],
                text=True,
                input="\n".join(
                    payload(budget, i, 8000000, data, [[p] for p in paths])
                ),
            )
            rows = [list(map(int, r.split())) for r in txt.splitlines()]
            assert rows[0] == [1] * 4 and rows[-1][-1] == 0
            found = [replay(letters, info, r[1:], i) for r in rows[1:-1]]
            assert all(t[1] for t, fees in found)
            return [i, ids, paths, rows[-1], found]

        with ThreadPoolExecutor(4) as pool:
            return dict(budget=budget, results=list(pool.map(one, work)))
