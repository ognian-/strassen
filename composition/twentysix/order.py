"""Forward last-use lower bounds inside the arithmetic strata."""

from tempfile import TemporaryDirectory
from subprocess import check_output
from ..nine.matrix import build
from .common import get, HERE
from .compiler import blocks, partial, compile_pair, verify, live


def run(times, inputs):
    panel = get("compiler")
    lib = list(blocks())
    data = []
    plans = []
    jobs = get("compiler", inputs)["records"]
    for pos, lo, hi, *_ in jobs:
        m, i, j, k = panel["records"][pos][:4]
        x = partial(i, lib[i][1], (m ^ (lib[i][0] & lib[j][0])) | k)
        y = partial(j, lib[j][1], m ^ k)
        t, _ = compile_pair(x, y, m)
        plans.append(t)
        data.extend([len(t["ops"]), lo, hi, len(t["outputs"]), *map(abs, t["outputs"])])
        data.extend(abs(v) for op, u, w in t["ops"] for v in (u, w))
    result = []
    with TemporaryDirectory() as d:
        exe = build(d, "order", HERE)
        rows = check_output(
            [exe], input=" ".join(map(str, data)), text=True
        ).splitlines()
    for line, t, (pos, lo, hi, *_) in zip(rows, plans, jobs, strict=True):
        seq = []
        trials = []
        it = iter(map(int, line.split()))
        for cap in it:
            if cap < 0:
                break
            visits, ok = next(it), next(it)
            trials.append([cap, visits, ok])
            if not ok:
                lo = cap + 1
            if ok == 1:
                seq = [next(it) for op in t["ops"]]
                index = dict(zip(seq, range(19, 19 + len(seq))))

                def rename(v):
                    return (1 if v >= 0 else -1) * index.get(abs(v), abs(v))

                alt = dict(
                    t,
                    ops=[
                        [op, rename(a), rename(b)]
                        for j in seq
                        for op, a, b in [t["ops"][j - 19]]
                    ],
                    outputs=list(map(rename, t["outputs"])),
                )
                alt["peak"] = live(alt)
                assert lo <= alt["peak"] <= cap
                verify(alt)
                hi = alt["peak"]
        assert lo <= hi
        result.append([pos, lo, hi, trials, seq])
    return result
