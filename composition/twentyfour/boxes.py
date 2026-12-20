"""Streaming full tied paths, with exact multiplicities from the cyclic optimizer."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build
from ..twentythree.boxes import b, requests, wires
from ..twentythree.targets import compile_path
from .common import get
from .walsh import circuits

NAMES = "windows boxes coefficients direct_adds ring_adds reads incidence wraps negations ties tied winners placed cap_survive score max_ties".split()


def samples(stream):
    ties = total = best = 0
    for i in range(len(stream) - 8):
        t, boxes = requests(stream[i : i + 9])
        full = b.direct(t, boxes)
        row = [x for w in full for x in w]
        v = max(row, key=abs)
        ties += sum(abs(x) == abs(v) for x in row)
        total += abs(v)
        best += v
    return ties, total, best


def run(times, inputs):
    result = []
    walsh = []
    with TemporaryDirectory() as d:
        exe = build(d, "boxes", Path(__file__).parent)

        def run_block(streams):
            payload = "".join(
                str(len(stream))
                + " "
                + " ".join(str(x) for v in stream for x in v)
                + "\n"
                for stream in streams
            )
            lines = check_output([exe], input=payload, text=True).splitlines()
            return [
                dict(zip(NAMES, map(int, line.split()), strict=True)) for line in lines
            ]

        for name, prog in circuits().items():
            stream = wires(prog)
            row = run_block([stream])[0]
            assert samples(stream) == (row["ties"], row["score"], row["winners"])
            walsh.append([name, len(stream), row])
        cache = {}
        for f, base in zip(get("rotations", inputs), get("rotations"), strict=True):
            assert f["z"] == base["z"]
            corners = []
            for g, paths in zip(base["graphs"], f["programs"]):
                stats = Counter()
                weights = Counter()
                peak = 0
                control = None
                for index, n, y, x, m in paths:
                    assert len(set(y)) == len(y)
                    weights[tuple(y)] += n
                    if control is None:
                        control = [list(t) for t in zip(x, y, m)]
                nodes, _, _ = compile_path(g, control)
                clades = [
                    tuple(2 * (s >> h & 1) for h in range(16)) for s, _, _ in nodes
                ]

                def stream(y):
                    return clades + [
                        tuple(1 - 2 * (s >> h & 1) for h in range(16)) for s in y
                    ]

                todo = [y for y in weights if (tuple(g), y) not in cache]
                for i in range(0, len(todo), 256):
                    part = todo[i : i + 256]
                    a = run_block([stream(y) for y in part])
                    for y, t in zip(part, a, strict=True):
                        cache[tuple(g), y] = t
                for y, n in weights.items():
                    r = cache[tuple(g), y]
                    for k, v in r.items():
                        if k != "max_ties":
                            stats[k] += n * v
                    peak = max(peak, r["max_ties"])
                y = next(iter(weights))
                row = cache[tuple(g), y]
                assert samples(stream(y)) == (row["ties"], row["score"], row["winners"])
                corners.append(
                    [
                        len(paths),
                        len(weights),
                        sum(weights.values()),
                        dict(stats, max_ties=peak),
                    ]
                )
            result.append(dict(z=f["z"], corners=corners))
    return dict(walsh=walsh, rotation=result, unique=len(cache))
