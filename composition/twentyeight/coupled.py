"""Filter by the pre-edit common optimizer, then recheck both exact prices."""

from concurrent.futures import ThreadPoolExecutor
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build
from .common import HERE, get
from .representations import tables


def solve(inputs, budget, cap):
    _, _, laws = tables()
    data = "\n".join(" ".join(map(str, t)) for l in laws for t in l)
    addresses = get("representations", inputs)
    pre = get("ceiling", inputs)
    with TemporaryDirectory() as d:
        exe = build(d, "triple", HERE)

        def run(row):
            i = row["edit"]
            common = sorted(
                {tuple(t[2:]) for t in addresses[i]["pre"] + pre[i] if t[1] <= budget}
            )
            pairs = [
                (tuple(a[2:]), tuple(b[2:]))
                for a, b, *_ in row["remaining"]
                if max(a[1], b[1]) <= budget
            ]
            pool = sorted(set(common) | {r for pair in pairs for r in pair})
            items = [*pool, *common, *(r for pair in pairs for r in pair)]
            txt = (
                f"{budget} {i + 1} {cap}\n"
                + data
                + f"\n{len(pool)} {len(common)} {len(pairs)}\n"
                + "\n".join(" ".join(map(str, [len(t), *t])) for t in items)
            )
            raw = check_output([exe], input=txt, text=True)
            lines = [list(map(int, t.split())) for t in raw.splitlines()]
            last = lines.pop()
            assert last[0] == -2
            return dict(
                edit=i,
                possible=[len(common), len(pairs)],
                trials=last[1:],
                survivors=[t[1:] for t in lines if t[0] == -1],
                remaining=[t for t in lines if t[0] >= 0],
            )

        with ThreadPoolExecutor(2) as pool:
            return dict(
                budget=budget,
                cap=cap,
                results=list(pool.map(run, get("domains", inputs))),
            )


def run(times, inputs):
    return solve(inputs, 32, 20000)
