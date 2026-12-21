"""A third signed update after both children release their common parent."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentyfive import walsh as prior
from ..twentyseven import phase as charge
from ..twentyseven import walsh as last
from .common import get

x = prior.x
CASES = [(i, m, 241, (241, 255), (241, 255)) for i, m in enumerate([16, 48, 0, 8])]


def examples():
    lib = x.library()
    for t, mask, idx, left, right in CASES:
        q = x.Program(16)
        raw = lib[idx]
        m = [{i: i + 1 + 8 * side for i in range(8)} for side in range(2)]
        if t != 0:
            x.emit(q, raw, m[0], 1)
        if t != 2:
            x.emit(q, raw, m[1], 1)
        dx = m[0].get(8, 0)
        dy = m[1].get(8, 0)
        if t == 3:
            a = q.add(1, -dy)
            b = q.add(dx, 10)
        else:
            a = q.add(1, -10)
            b = q.add(-2, -9 if t == 2 else dy)
        s = q.add(a, b)
        first = q.add(s, -dx if t == 3 else -1)
        second = q.add(s, [2, 2, 10, -10][t])
        third = q.add(first, [-1, -dy, dx, dy][t])
        if t == 0:
            plus = {0: q.add(-third, -2), 1: q.add(-first, dy)}
            minus = {0: second}
        elif t == 1:
            plus = {0: q.add(-first, -dx), 1: -third}
            minus = {0: second}
        elif t == 2:
            plus = {0: q.add(-third, -10), 1: q.add(-first, -9)}
            minus = {0: q.add(second, 2)}
        else:
            plus = {0: first, 1: q.add(third, dx)}
            minus = {1: q.add(second, -9)}
        out = []
        for env, sg in [(plus, 1), (minus, -1)]:
            for i in range(8):
                if i not in env:
                    env[i] = q.add(m[0][i], sg * m[1][i])
            x.emit(q, raw, env, (1 << len(raw.p.ops)) - 1)
            out.extend(env[abs(j) - 1] * (1 if j > 0 else -1) for j in raw.p.outputs)
        q.outputs = [q.scale(t, 1) for t in out]
        q.check()
        row = dict(
            core=len(q.ops) - 16,
            ops=q.ops,
            outputs=q.outputs,
            ledger=q.ledger(),
            parameters=CASES[t],
            mixed=[a, b, s, first, second, third],
            trace=last.trace(q, s, first, second),
        )
        assert row["trace"]["last"] == second < third
        prior.literal(row)
        row["columns"] = [charge.old.prev.program(row, k, False) for k in (0, 8)]
        yield row


def scan(times):
    lib = x.library()
    names = sorted({w for b in lib for w in b.address})
    ids = {v: j for j, v in enumerate(names)}
    best = {}
    boundaries = 0
    start = perf_counter()
    for b in lib:
        for early, cross in x.boundaries(b.p):
            need = tuple(sorted(ids[w] for w in x.interface(b, cross)))
            best[need] = min(best.get(need, 99), x.tail(b, early, cross))
            boundaries += 1
    assert max(map(len, best)) <= 32
    times["suffixes"] = perf_counter() - start
    with TemporaryDirectory(prefix="xxviii-math-") as tmp:
        folder = Path(tmp)
        # Reuse the XIX producer parser and arm supplies. Enlarge the
        # coefficient range to include all signed consistency checks.
        prefix = (
            Path(prior.prior.prev.old.a.__file__)
            .with_suffix(".cpp")
            .read_text()
            .split("#ifdef XX_MIXED", 1)[0]
        )
        includes, setup = prefix.split("int main() {")
        (folder / "projection.h").write_text(includes.replace("17 * k", "41 * k"))
        (folder / "supply.h").write_text(setup)
        (folder / "walsh.cpp").write_text(
            Path(__file__).with_suffix(".cpp").read_text()
        )
        panel = folder / "inputs"
        with panel.open("w") as out:
            print(len(names), len(lib), len(best), file=out)
            for v in names:
                print(*v, file=out)
            for b in lib:
                print(len(b.deps), file=out)
                for w, deps in b.deps.items():
                    print(ids[w], deps, file=out)

            for req, t in sorted(best.items()):
                print(t, len(req), *req, file=out)

            for t, mask, idx, first, second in CASES:
                print(t, mask, idx, file=out)
                for j, c in (first, second):
                    req = sorted(ids[w] for w in x.interface(lib[j], c))
                    print(len(req), *req, file=out)
        start = perf_counter()
        exe = folder / "walsh"
        check_output(
            [
                "g++",
                "-march=native",
                "-O3",
                "-std=c++17",
                str(folder / "walsh.cpp"),
                "-o",
                str(exe),
            ]
        )
        times["build"] = perf_counter() - start
        start = perf_counter()
        with panel.open() as inp:
            raw = check_output([exe], stdin=inp, text=True).splitlines()
        times["join"] = perf_counter() - start
    rows = [list(map(int, r.split())) for r in raw]

    assert len(rows) == 36
    witnesses = list(examples())
    for row, witness in zip(rows[-4:], witnesses, strict=True):
        t, mask, price, r, s = row
        assert witness["core"] == 6 - mask.bit_count() + price + r + s
    return dict(
        boundaries=boundaries,
        interfaces=len(best),
        producers=len(lib),
        labels=len(names),
        sets=rows[0],
        histogram=rows[1:27],
        join=rows[27],
        templates=["XX", "XY", "YX", "YY"],
        signed=rows[-8:-4],
        controls=rows[-4:],
        examples=witnesses,
    )


def run(times, inputs):
    result = scan(times)
    old = get("walsh")
    assert json.loads(json.dumps(list(last.examples()))) == old["examples"]
    assert all(
        not x[-1]
        for x in old["signed"]
        + old["legacy"]["signed"]
        + old["legacy"]["prior"]["signed"]
        + old["legacy"]["prior"]["models"]
    )
    assert old["legacy"]["prior"]["charges"] == [
        ["alternating", 11],
        ["one update", 11],
    ]
    t = perf_counter()
    before = get("phase")
    assert (
        json.loads(json.dumps(charge.schedules(charge.augmented())))
        == before["schedules"]
    )
    assert all(v["price"] == 21 for v in before["schedules"])
    times["storage"] = perf_counter() - t
    result.update(
        previous=old["signed"],
        legacy=old["legacy"],
        isolated=old["examples"][-1]["core"],
        crossings=[
            charge.schedule("update" + str(i), v, True)
            for i, v in enumerate(result["examples"])
        ],
    )
    return result
