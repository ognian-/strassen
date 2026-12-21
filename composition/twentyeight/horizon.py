"""Close the one-reload gaps on held winners."""

from collections import Counter
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build
from .common import HERE, XXV, get
from .order import blocks, make, permute, spill, verify


def run(times, inputs):
    panel = get("compiler", XXV)
    lib = list(blocks())
    data = []
    plans = []
    hist = Counter()
    for pos, a, (v, w), seq in get("order", inputs)["rows"]:
        assert w == a - 17 and a - 16 <= v <= a - 15
        if v == a - 16:
            hist[a, v, w] += 1
            continue
        plan, _ = make(lib, panel["records"][pos])
        plans.append((pos, a, plan, v, w))
        data.extend(
            [
                len(plan["ops"]),
                a - 16,
                len(plan["outputs"]),
                *map(abs, plan["outputs"]),
                *(abs(x) for op, b, c in plan["ops"] for x in [b, c]),
            ]
        )
    with TemporaryDirectory() as d:
        rows = check_output(
            [build(d, "joint", HERE)], input=" ".join(map(str, data)), text=True
        ).splitlines()
    result = []
    for (pos, a, plan, v, w), line in zip(plans, rows, strict=True):
        size, ok, *seq = map(int, line.split())
        if ok:
            new = permute(plan, seq)
            verify(new)
            assert spill(new, 16)[0] == v - 1
            r = spill(new, 17)[0]
            hist[a, v - 1, r] += 1
        else:
            hist[a, v, w] += 1
        result.append([pos, size, ok, seq])
    return dict(
        rows=result, hist=sorted(hist.items()), prior=get("horizon")["decisions"]
    )
