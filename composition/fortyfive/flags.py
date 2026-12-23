"""One consumer flag across all layers, with an exact panel cover."""

from pathlib import Path
from random import Random
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fortyfour.compiler import alternatives, c
from .common import get


def run(times, inputs):
    z = get("third", inputs)
    failures = z["summary"]["misses"]
    ids = sorted({j for j, *_ in failures})
    text = []
    for k in z["seeds"]:
        p = list(range(1, 67))
        Random(k).shuffle(p)
        text += p
    for j in ids:
        t = next(iter(c.schedules()))[2]
        for edit in z["cases"][j][1:]:
            t = next(p for e, p in alternatives(t) if e == edit)
        for h in range(19, 135):
            text.extend([j, h, len(t["outputs"])])
            for _, x, y in t["ops"]:
                text.extend((abs(x), abs(y)))
            text.extend(map(abs, t["outputs"]))
    src = Path(__file__).with_name("pilots") / "ordered.cpp"
    with TemporaryDirectory() as d:
        path = Path(d)
        check_call(
            [
                "g++",
                "-DTHIRD",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-DFLAGS",
                src,
                "-o",
                path / "flags",
            ]
        )
        out = check_output([path / "flags"], input=" ".join(map(str, text)), text=True)
    family = {}
    rows = []
    for n, line in enumerate(out.splitlines()):
        j, _, _, *parts = map(int, line.split())
        r = z["records"][str(j)][2]
        assert parts[-4:] == r[-1]
        k = 19 + n % 116
        saved = [
            i
            for i, (case, t, _) in enumerate(failures)
            if j == case and max(parts[20 + t], parts[24 + t]) == parts[28 + t]
        ]
        family[k] = family.get(k, 0) + sum(1 << i for i in saved)
        rows.append([j, k, saved])
    live = {j: family.pop(68 + j) for j in range(1, 67)}
    wide = family.pop(68)
    joint = family.pop(67)
    dp = {0: []}
    for k, v in family.items():
        for m, p in list(dp.items()):
            if m | v not in dp or len(dp[m | v]) > len(p) + 1:
                dp[m | v] = p + [k]
    target = max(dp, key=int.bit_count)
    assert (family[21] | family[33]) & ~joint == 0
    return dict(
        live=sorted(live.items()),
        wide=wide,
        joint=joint,
        rows=rows,
        first=next((k for k, m in family.items() if m & 3 == 3), None),
        cover=dp[target],
        saved=target.bit_count(),
        dp=len(dp),
    )
