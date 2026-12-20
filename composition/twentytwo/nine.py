"""Preserve XX's shuffle at 64 and extend the deep run without retesting any old exclusion."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from ..campaign20 import ARCHIVE
from ..thirteen.matrix import survey, variants


def compile_sources(path):
    # Isolate the different quotas and emit the two actual projection addresses.
    # Preserve the archived implementation of each necessary test.
    base = Path(__file__).resolve().parents[1]

    def source(name):
        p = base / name
        return p.read_text().replace('#include "../', f'#include "{base}/')

    census = source("nineteen/population.cpp")
    assert census.count("b.live.size() : 128;") == 1
    (path / "more.cpp").write_text(
        "#define DEEP_SAMPLE\n" + census.replace("b.live.size() : 128;", "b.live.size() : 192;")
    )
    header = source("twenty/projection.h")
    assert header.count("12 : 96") == 1
    header = (
        header.replace("12 : 96", "12 : 256")
        .replace("int trials =", "int a[4]={}; int trials =")
        .replace(
            "Tensor z = project(v, j, w);",
            "a[0]=i; a[1]=u; a[2]=j; a[3]=w; Tensor z = project(v, j, w);",
        )
    )
    code = source("nineteen/matrix.cpp")
    code = code.replace(f'#include "{base}/twenty/projection.h"', header)
    code = code.replace("r.extra();", "for(int x:r.a) std::cout << ' ' << x; r.extra();")
    (path / "nine.cpp").write_text("#define XX_LIBRARY\n" + code)


def run(times, inputs):
    panel = json.loads((ARCHIVE / "population.json").read_text())
    old = json.loads((ARCHIVE / "matrix.json").read_text())
    with TemporaryDirectory() as d:
        path = Path(d)
        compile_sources(path)
        refreshed = survey("more", [(k, []) for k, _ in variants()], times, 4, path)
        tags = {}
        jobs = []
        for k, lines in refreshed.items():
            prior = {m: r for m, r, *_ in old[k]}
            tags[k] = {}
            for line in lines:
                tag, n, r, *ms = line.split()
                b = panel[k][tag]
                masks = list(map(int, ms))
                assert (int(n), int(r)) == (b["count"], b["rejected"])
                assert masks[: len(b["sample"])] == b["sample"] and len(set(masks)) == len(masks)
                if tag[-1] != "9":
                    continue
                assert len(masks) == min(192, int(n) - int(r))
                for m in masks:
                    if not prior.get(m):
                        tags[k][m] = (tag, int(m in prior))
            todo = list(tags[k])
            jobs.extend((k, todo[i : i + 12]) for i in range(0, len(todo), 12))
        answers = survey("nine", jobs, times, 4, path)
    out = {}
    for k, rows in answers.items():
        out[k] = []
        for m, line in zip(tags[k], rows, strict=True):
            z = list(map(int, line.split()))
            assert len(z) == 22 and z[0] == m and z[1] in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)
            # [mask, reason, raw paths, low, high, incident x2, three plant fields,
            #  final path x4, eight/deep/tests/reused x2].
            out[k].append([m, *tags[k][m], z[1], z[2] - z[17], *z[10:14], z[7] - z[21]])
    return out
