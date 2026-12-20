"""Keep a nine-row register across physical visits, including the wrap signs."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from ..nine.matrix import build
from ..twentyfour.boxes import NAMES, samples, wires, compile_path
from .common import get, XXIII
from .walsh import circuits


def stream(graph, path):
    nodes, _, live = compile_path(graph, path)
    return [tuple(2 * (s >> h & 1) for h in range(16)) for s, _, _ in nodes] + [
        live[y] for x, y, m in path
    ]


def combine(rows):
    a = Counter()
    for r, n in rows:
        for k, v in r.items():
            if k in ("peak", "max_ties"):
                a[k] = max(a[k], v)
            else:
                a[k] += v * n
    return a


def run(times, inputs):
    result = []
    walsh = []
    with TemporaryDirectory() as d:
        exe = build(d, "boxes", Path(__file__).parent)

        def block(jobs):
            text = "".join(
                f"{len(t)} {offset} {warm} "
                + " ".join(str(x) for v in t for x in v)
                + "\n"
                for t, offset, warm in jobs
            )
            return [
                dict(zip(NAMES + ["peak", "end"], map(int, line.split()), strict=True))
                for line in check_output([exe], input=text, text=True).splitlines()
            ]

        for name, prog in circuits().items():
            seq = wires(prog)
            a = block([(seq, i, 0) for i in range(9)])
            r = a[0]
            assert samples(seq) == (r["ties"], r["score"], r["winners"])
            assert all(
                all(v[k] == r[k] for k in r if k not in ("negations", "wraps"))
                for v in a
            )
            walsh.append([name, len(seq), r, [[v["wraps"], v["negations"]] for v in a]])
        cache = {}
        # An eight-row lookahead is a fixed clade prefix independent
        # of the next chosen path. Thus full optimal-tour marginals suffice.
        for f, base, control, extra in zip(
            get("rotations"),
            get("rotations", XXIII),
            get("boxes")["rotation"],
            get("rotations", inputs),
            strict=True,
        ):
            graphs = base["graphs"]
            prefix = [stream(g, []) for g in graphs]
            assert all(len(t) == 15 for t in prefix)
            n = f["wire"]["total"]
            corners = []
            for j, paths in enumerate(f["programs"]):
                counts = Counter()
                for _, freq, y, x, m in paths:
                    counts[tuple(y)] += freq
                assert sum(counts.values()) == n
                tail = prefix[j + 1][:8] if j < 3 else []

                def seq(y):
                    return prefix[j] + [
                        tuple(1 - 2 * (s >> h & 1) for h in range(16)) for s in y
                    ]

                def key(y):
                    return (tuple(prefix[j]), tuple(tail), j, y)

                todo = [y for y in counts if key(y) not in cache]
                for i in range(0, len(todo), 128):
                    part = todo[i : i + 128]
                    a = block([(seq(y), 0, 0) for y in part])
                    b = block(
                        [(seq(y) + tail, len(seq(y)) * j, int(j > 0)) for y in part]
                    )
                    for y, u, v in zip(part, a, b, strict=True):
                        cache[key(y)] = (u, v)
                reset, continuous = [
                    combine((cache[key(y)][i], freq) for y, freq in counts.items())
                    for i in (0, 1)
                ]
                assert all(reset[k] == control["corners"][j][3][k] for k in NAMES)
                corners.append([reset, continuous])
            # Replay a full traversal and compare the split including physical offset.
            paths = [
                next(t for t in a if t[0] == i)
                for a, i in zip(f["programs"], f["wire"]["example"])
            ]
            whole = sum(
                (
                    stream(g, list(zip(x, y, m)))
                    for g, (_, _, y, x, m) in zip(graphs, paths)
                ),
                [],
            )
            r = block([(whole, 0, 0)])[0]
            split = combine(
                (
                    cache[
                        (
                            tuple(prefix[j]),
                            tuple(prefix[j + 1][:8]) if j < 3 else (),
                            j,
                            tuple(t[2]),
                        )
                    ][1],
                    1,
                )
                for j, t in enumerate(paths)
            )
            assert all(r[k] == split[k] for k in r if k != "end"), [
                (k, r[k], split[k]) for k in r if r[k] != split[k]
            ]
            assert samples(whole) == (r["ties"], r["score"], r["winners"])
            menus = {}
            for name in ("values", "wire"):
                options = extra["costs"][name + "/1/1/1"][1]
                jobs = [
                    (
                        sum(
                            (stream(g, extra["paths"][i]) for g, i in zip(graphs, ids)),
                            [],
                        ),
                        0,
                        0,
                    )
                    for ids, _, _ in options
                ]
                v = block(jobs)
                menus[name] = [
                    min(t["peak"] for t in v),
                    len(v),
                    combine((t, 1) for t in v),
                ]
            result.append(
                dict(z=f["z"], tours=n, corners=corners, extended=menus, example=r)
            )
    peak = min(t[2]["peak"] for t in walsh)
    return dict(
        walsh=walsh,
        peak=peak,
        best=[t[0] for t in walsh if t[2]["peak"] == peak],
        tours=result,
        unique=len(cache),
    )
