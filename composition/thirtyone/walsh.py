"""Recheck both mixed roots, one common gate and three fixed outputs."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentynine.readings import w


def compress(results):
    # Store every charge class and one schedule per distinct operation order.
    out = []
    for raw, count, changed, rows in results:
        orders = {}
        classes = []
        for costs, (n, key, sched) in rows:
            assert sched["price"] == 21
            label = orders.setdefault(tuple(sched["order"]), len(orders))
            classes.append([costs, n, key, label])
        out.append(
            dict(
                raw=raw,
                live=count,
                changed=changed,
                classes=classes,
                orders=list(orders),
            )
        )
    return out


def run(times, inputs):
    result = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "mixed"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("mixed.cpp"),
                "-o",
                exe,
            ]
        )
        for record in w.examples():
            root, _, s, t, u, v = record["mixed"]
            assert all(
                not set(range(root, s + 1)) & set(map(abs, z[:2]))
                for z in record["ops"][v - 16 :]
            )
            q = w.x.Program(16)
            q.ops = record["ops"][: v - 16]
            q.outputs = list(range(1, v + 1))
            cols = list(
                zip(*(q.execute([int(i == j) for i in range(16)]) for j in range(16)))
            )
            raw = " ".join(map(str, [root, *[x for h in cols for x in h]]))
            rows = check_output([exe], input=raw, text=True).splitlines()
            count = changed = 0
            front = {}
            old = record["ops"][root - 17 : root - 15]
            for row in rows:
                it = iter(map(int, row.split()))
                key = [(i, j, 0) for i, j in zip(it, it)]
                z = w.x.Program(16)
                z.ops = record["ops"][: root - 17] + key + record["ops"][v - 16 :]
                z.outputs = record["outputs"]
                try:
                    ledger = z.ledger()
                except ArithmeticError:
                    continue
                z.check()
                data = dict(record, ops=z.ops, ledger=ledger)
                cs = [w.charge.old.prev.program(data, k, False) for k in (0, 8)]
                count += 1
                changed += all(x != y for x, y in zip(old, key[:2]))
                ck = tuple(map(tuple, cs))
                if ck not in front:
                    front[ck] = [0, key, w.charge.schedule("shared", data, True)]
                front[ck][0] += 1
            result.append(
                [
                    len(rows),
                    count,
                    changed,
                    sorted(
                        front.items(),
                        key=lambda z: (max(map(max, z[0])), sum(map(sum, z[0]))),
                    ),
                ]
            )
    return compress(result)
