"""Interleave successive signed cones with an explicitly protected return."""

import json
from subprocess import check_output
from tempfile import TemporaryDirectory
from pathlib import Path
from ..twentysix.boxes import circuits, wires, samples, NAMES, build, run as replay
from .common import get, ARCHIVE, HERE


def schedule(t, reverse, flip, look):
    out = t["outputs"][::-1] if reverse else t["outputs"]
    ids = {i: i for i in range(17)}
    cones = []
    for v in out:
        seen = set()
        seq = []

        def visit(u):
            i = abs(u)
            if i >= 17 and i not in seen:
                seen.add(i)
                a, b, k = t["ops"][i - 17]
                if flip and not k:
                    visit(b)
                visit(a)
                if not flip and not k:
                    visit(b)
                seq.append(i)

        visit(v)
        cones.append(seq)
    order = []
    ops = []
    returns = []
    turns = 0

    def read(v):
        return ids[abs(v)] * (1 if v > 0 else -1)

    for i, v in enumerate(out):
        j = 0
        while abs(v) not in ids:
            # Alternate earliest missing ancestors from the pending returns.
            k = (j % min(look, len(out) - i)) + i
            j += 1
            q = next((x for x in cones[k] if x not in ids), None)
            if q is None:
                continue
            if k != i and q not in cones[i]:
                turns += 1
            a, b, d = t["ops"][q - 17]
            ops.append([read(a), b if d else read(b), d])
            order.append(q)
            ids[q] = len(ops) + 16
        returns.append([len(ops), read(v)])
    seq = wires(dict(ops=ops, outputs=list(map(read, t["outputs"]))))
    assert len(order) == len(t["ops"]) == len(set(order))
    # A returned signed vector occupies a separate slot until the next
    # return. The nine-row buffer may overwrite its producing row.
    prev = None
    hold = 0
    for j, (end, v) in enumerate(returns):
        if prev is not None:
            start, x = prev
            hold += end - start
            assert tuple((1 if x > 0 else -1) * u for u in seq[abs(x) - 17]) == tuple(
                4 * (-1) ** ((h & (16 - j if reverse else j - 1)).bit_count() % 2)
                for h in range(16)
            )
        prev = end, v
    return seq, order, turns, returns, hold


def run(times, inputs):
    panel = get("boxes")
    assert json.loads(json.dumps(replay({}, ARCHIVE))) == panel
    results = []
    with TemporaryDirectory() as d:
        code = (HERE.parent / "twentyfive/boxes.cpp").read_text()
        i = code.index("// Independent direct sums")
        assert code[i:].count("if (add)") == 2
        (Path(d) / "literal.cpp").write_text(
            code[:i] + code[i:].replace("if (add)", "")
        )
        exe = build(d, "literal", Path(d))
        for name, t in circuits().items():
            for reverse in (0, 1):
                for flip in (0, 1):
                    for look in (2, 4, 16):
                        seq, order, n, returns, hold = schedule(t, reverse, flip, look)
                        text = "".join(
                            f"{len(seq)} {i} 0 "
                            + " ".join(str(x) for v in seq for x in v)
                            + "\n"
                            for i in range(9)
                        )
                        rows = [
                            dict(
                                zip(
                                    NAMES + ["peak", "end"],
                                    map(int, s.split()),
                                    strict=True,
                                )
                            )
                            for s in check_output(
                                [exe], input=text, text=True
                            ).splitlines()
                        ]
                        u = rows[0]
                        assert all(
                            all(
                                v[k] == u[k]
                                for k in u
                                if k not in ("wraps", "negations")
                            )
                            for v in rows
                        )
                        assert samples(seq) == (u["ties"], u["score"], u["winners"])
                        results.append(
                            [
                                name,
                                reverse,
                                flip,
                                look,
                                order,
                                n,
                                returns,
                                hold,
                                u,
                                [[r["wraps"], r["negations"]] for r in rows],
                            ]
                        )
    return dict(control=panel["total"], rows=results)
