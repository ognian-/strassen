"""Keep a nine-row register across physical visits, including the wrap signs."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from ..nine.matrix import build
from ..twentyfour.boxes import NAMES, samples, wires, compile_path
from .common import get, XXIII, XXIV
from ..twentyfive.walsh import circuits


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
        exe = build(d, "boxes", Path(__file__).parent.parent / "twentyfive")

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

        prior = get("boxes")
        for (name, prog), control in zip(
            circuits().items(), prior["walsh"], strict=True
        ):
            assert name == control[0]
            options = []
            for rev in (0, 1):
                for right in (0, 1):
                    ids = {i: i for i in range(17)}
                    order = []
                    ops = []

                    def visit(v):
                        i = abs(v)
                        if i not in ids:
                            a, b, k = prog["ops"][i - 17]
                            if right:
                                y = visit(b) if not k else b
                                x = visit(a)
                            else:
                                x = visit(a)
                                y = visit(b) if not k else b
                            ops.append((x, y, k))
                            order.append(i)
                            ids[i] = 16 + len(ops)
                        return ids[i] if v >= 0 else -ids[i]

                    outs = prog["outputs"]
                    for v in outs[::-1] if rev else outs:
                        visit(v)
                    assert len(ops) == len(prog["ops"])
                    seq = wires(dict(ops=ops, outputs=list(map(visit, outs))))
                    rows = block([(seq, i, 0) for i in range(9)])
                    t = rows[0]
                    assert samples(seq) == (t["ties"], t["score"], t["winners"])
                    assert all(
                        all(v[k] == t[k] for k in t if k not in ("negations", "wraps"))
                        for v in rows
                    )
                    options.append(
                        [
                            rev,
                            right,
                            order,
                            t,
                            [[v["wraps"], v["negations"]] for v in rows],
                        ]
                    )
            seq = wires(prog)
            assert block([(seq, 0, 0)])[0] == control[2]
            walsh.append([name, options])
        total = 0
        for f, base, control in zip(
            get("rotations", XXIV), get("rotations", XXIII), prior["tours"]
        ):
            n = f["wire"]["total"]
            assert n == control["tours"]
            total += n
            path = [
                next(t for t in a if t[0] == i)
                for a, i in zip(f["programs"], f["wire"]["example"])
            ]
            whole = sum(
                (
                    stream(g, list(zip(x, y, m)))
                    for g, (_, _, y, x, m) in zip(base["graphs"], path)
                ),
                [],
            )
            assert block([(whole, 0, 0)])[0] == control["example"]
            result.append([n, control["corners"], control["example"]])
        return dict(walsh=walsh, total=total, tours=result)
