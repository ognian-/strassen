"""Two updates on the same arm, with a timed release of their parent."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentyfive import walsh as prior
from ..twentysix import walsh as last
from .common import get

x = prior.x

CASES = [
    (0, 16, 241, (241, 255), (241, 255)),
    (1, 16, 241, (241, 255), (241, 255)),
    (2, 31, 114, (122, 2047), (114, 1535)),
]


def examples():
    lib = x.library()
    for t, mask, idx, left, right in CASES:
        q = x.Program(16)
        raw = lib[idx]
        m = [{i: i + 1 + 8 * side for i in range(8)} for side in range(2)]
        for j, row in enumerate(m):
            x.emit(q, raw, row, 7 if t == 2 else 0 if (not j and t == 1) else 1)
        if t < 2:
            a = q.add(1, m[1][8])
            b = q.add(2, 9)
            s = q.add(a, b)
            g = q.add(s, -2)
            h = q.add(g, m[0][8]) if not t else q.add(s, -1)
            plus = {0: q.add(g, -m[1][8]), 1: h}
            minus = {}
        else:
            a, b, c = [q.add(i, i + 8) for i in (6, 7, 8)]
            s = q.add(a, b)
            g = q.add(s, c)
            plus = {5: a, 6: b, 7: c, 9: s, 10: g}
            minus = {}
        out = []
        for (k, cross), env, sg in [(left, plus, 1), (right, minus, -1)]:
            arm = lib[k]
            for i in range(11):
                if cross >> i & 1 and i not in env:
                    env[i] = q.add(m[0][i], sg * m[1][i])
            early = next(e for e, r in x.boundaries(arm.p) if r == cross)
            x.emit(q, arm, env, ((1 << len(arm.p.ops)) - 1) ^ (early >> 8))
            out.extend(env[abs(j) - 1] * (1 if j > 0 else -1) for j in arm.p.outputs)
        q.outputs = [q.scale(t, 1) for t in out]
        q.check()
        row = dict(
            core=len(q.ops) - 16,
            ops=q.ops,
            outputs=q.outputs,
            ledger=q.ledger(),
            parameters=CASES[t],
        )
        prior.literal(row)
        if t < 2:
            row["mixed"] = [a, b, s, g, h]
            row["trace"] = trace(q, s, g, h)
        yield row


def trace(q, s, g, h):
    last_use = {}
    for i, (a, b, k) in enumerate(q.ops, 17):
        for r in (a, b):
            if r:
                last_use[abs(r)] = i
    last_use.update({abs(j): 17 + len(q.ops) for j in q.outputs})
    assert last_use[s] in (g, h)
    # A reset at the boundary can immediately reuse every dead slot.
    live = set(range(1, 17))
    widths = []
    retired = []
    for i, (a, b, k) in enumerate(q.ops, 17):
        assert abs(a) in live and (not b or abs(b) in live)
        dropped = [j for j in sorted(live) if last_use[j] == i]
        live.difference_update(dropped)
        live.add(i)
        retired.append(dropped)
        widths.append(len(live))
        if i == h:
            assert s not in live
    assert live == set(map(abs, q.outputs))
    return dict(last=last_use[s], reset=h, retired=retired, widths=widths)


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
    with TemporaryDirectory(prefix="xxvii-math-") as tmp:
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

    assert len(rows) == 33 and all(not r[-1] for r in rows[-5:-3])
    witnesses = list(examples())
    for row, witness in zip(rows[-3:], witnesses):
        t, mask, price, r, s = row
        # Isolated credit diagnostic fixes arm 114 one operation above arm 214.
        assert witness["core"] == 5 - mask.bit_count() + 2 * price + r + s + int(
            t == 2
        ) + int(t == 1)
    return dict(
        boundaries=boundaries,
        interfaces=len(best),
        producers=len(lib),
        labels=len(names),
        sets=rows[0],
        histogram=rows[1:27],
        join=rows[27],
        templates=["chain", "siblings"],
        signed=rows[-5:-3],
        controls=rows[-3:],
        examples=witnesses,
    )


def run(times, inputs):
    result = scan(times)
    oldtimes = {}
    old = last.run(oldtimes, inputs)
    assert json.loads(json.dumps(old)) == get("walsh")
    times.update({"legacy_" + k: v for k, v in oldtimes.items()})
    result["legacy"] = dict(
        signed=old["signed"],
        prior=old["legacy"],
    )
    return result
