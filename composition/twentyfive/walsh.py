"""Signed extensions of the mixed-gate library and literal program identities."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from ..twentyfour import walsh as prior

x = prior.x


def fresh():
    lib = x.library()
    for name in ("raw", "shared", "independent160", "independent221"):
        q = x.Program(16)
        plus = {}
        minus = {}
        pp = mm = 0
        if name == "raw":
            a = q.add(1, 10)
            b = q.add(2, 9)
            p = q.add(a, -b)
            t = q.add(p, 2)
            minus = {8: -p, 0: q.add(t, -10)}
            arms = (241, 241)
            mm = 1
        elif name == "shared":
            dx = q.add(-1, 2)
            dy = q.add(-9, 10)
            a = q.add(1, 9)
            b = q.add(dx, dy)
            p = q.add(a, b)
            t = q.add(p, a)
            plus = {0: a, 1: p, 8: t}
            arms = (161, 241)
            pp = 1
        else:
            offset = int(name == "independent160")
            a = q.add(2 + offset, 10 + offset)
            b = q.add(3 + offset, 11 + offset)
            c = q.add(1 + offset, 9 + offset)
            p = q.add(b, -a)
            t = q.add(p, c)
            plus = {offset: c, offset + 1: a, offset + 2: b, 8: p, 9: t}
            arms = (160 if offset else 221, 241)
            pp = 3
        out = []
        for sign, env, j, cut in ((1, plus, arms[0], pp), (-1, minus, arms[1], mm)):
            arm = lib[j]
            mask = ((1 << len(arm.p.ops)) - 1) ^ cut
            need = {
                abs(t) - 1
                for k, row in enumerate(arm.p.ops)
                if mask >> k & 1
                for t in row[:2]
                if t and abs(t) <= 8
            }
            for h in sorted(need):
                if h not in env:
                    env[h] = q.add(h + 1, sign * (h + 9))
            x.emit(q, arm, env, mask)
            out.extend(env[abs(k) - 1] * (1 if k > 0 else -1) for k in arm.p.outputs)
        q.outputs = [q.scale(t, 1) for t in out]
        q.check()
        yield (
            name,
            dict(
                core=len(q.ops) - 16,
                ops=q.ops,
                outputs=q.outputs,
                ledger=q.ledger(),
                arms=arms,
            ),
        )


def literal(p):
    live = set(map(abs, p["outputs"]))
    for i, op in reversed(list(enumerate(p["ops"], 17))):
        assert i in live
        live.update(abs(t) for t in op[:2] if t)
    assert live == set(range(1, 17 + len(p["ops"])))
    return tuple(map(tuple, p["ops"])), tuple(p["outputs"])


def circuits():
    bank = prior.circuits()
    bank.update(fresh())
    assert len({literal(r) for r in bank.values()}) == len(bank)
    return bank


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
    with TemporaryDirectory(prefix="xxv-math-") as tmp:
        folder = Path(tmp)
        # Reuse the XIX producer parser and arm supplies. Enlarge the
        # coefficient range to include all signed consistency checks.
        prefix = (
            Path(prior.prev.old.a.__file__)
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
            for t, mask, extra, first, second in (
                (0, 4, 0, (241, 255), (241, 509)),
                (1, 13, 1, (161, 511), (241, 255)),
                (2, 31, 0, (160, 1023), (241, 255)),
                (2, 31, 0, (221, 1023), (241, 255)),
            ):
                print(t, mask, ids[lib[241].wire[8][1]] + 1 if extra else 0, file=out)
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
    assert len(rows) == 35
    assert all(not r[-1] for r in rows[-7:-4])
    for row, (name, witness) in zip(rows[-4:], fresh()):
        t, mask, rawprice, r, s = row
        assert witness["core"] == 4 + (t == 2) - mask.bit_count() + 2 * rawprice + r + s
    return dict(
        boundaries=boundaries,
        interfaces=len(best),
        producers=len(lib),
        labels=len(names),
        sets=rows[0],
        histogram=rows[1:27],
        join=rows[27],
        templates=["raw update", "shared parent", "independent root"],
        signed=rows[-7:-4],
        controls=rows[-4:],
    )


def run(times, inputs):
    result = scan(times)
    oldtimes = {}
    result["predecessor"] = prior.scan(oldtimes)
    times.update({"legacy_" + k: v for k, v in oldtimes.items()})
    rows = circuits()
    for r in rows.values():
        assert r["ops"][-16:] == [(abs(i0), 0, 1) for i0, _, _ in r["ops"][-16:]]
        assert len(set(map(abs, r["outputs"]))) == 16
    result.update(
        examples=rows,
        charges={
            key: (
                [["alternating", 11], ["one update", 11]]
                if key == "attain"
                else [[key, None]]
            )
            for key in rows
        },
    )
    return result
