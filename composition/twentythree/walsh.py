"""Two mixed roots with two dependent changes, in the XXII library."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentytwo import walsh as old

x = old.x


def circuits():
    lib = x.library()
    arm = lib[241]
    assert lib[162].p.ops[0] == (-1, 2, 0) and lib[161].p.ops[0] == (1, 2, 0)
    records = {}
    for mode in ("chain", "fork", "pair"):
        q = x.Program(16)
        dx = q.add(-1, 2)
        if mode == "chain":
            dy = q.add(-9, 10)
            r = q.add(1, 9)
            s = q.add(1, -9)
            u = q.add(r, dx)
            v = q.add(u, dy)
            plus = {0: r, 1: v}
            minus = {0: s, 1: q.add(2, -10)}
        elif mode == "fork":
            sy = q.add(9, 10)
            r = q.add(1, 10)
            s = q.add(1, 9)
            u = q.add(r, dx)
            v = q.add(r, -sy)
            plus = {0: s, 1: u}
            minus = {0: v, 1: q.add(2, -10)}
        else:
            r = q.add(1, 10)
            s = q.add(1, -10)
            u = q.add(r, dx)
            v = q.add(s, dx)
            plus = {0: q.add(1, 9), 1: u}
            minus = {0: q.add(1, -9), 1: v}
        out = []
        for sign, env in ((1, plus), (-1, minus)):
            env.update({j: q.add(j + 1, sign * (j + 9)) for j in range(2, 8)})
            x.emit(q, arm, env, (1 << len(arm.p.ops)) - 1)
            out.extend(env[abs(j) - 1] * (1 if j > 0 else -1) for j in arm.p.outputs)
        q.outputs = [q.scale(t, 1) for t in out]
        q.check()
        records[mode] = dict(
            ops=q.ops, outputs=q.outputs, ledger=q.ledger(), core=len(q.ops) - 16
        )
    return records


def scan():
    lib = x.library()
    names = sorted({w for b in lib for w in b.address})
    ids = {v: j for j, v in enumerate(names)}
    counts = Counter()
    for b in lib:
        for early, cross in x.boundaries(b.p):
            need = tuple(sorted(ids[w] for w in x.interface(b, cross)))
            counts[x.tail(b, early, cross), need] += 1
    # Only the least tail can improve a single-arm score at a fixed
    # interface. Keep multiplicity for the denominator.
    best = {}
    for tail, req in sorted(counts):
        best.setdefault(req, tail)
    plans = sorted((t, req) for req, t in best.items() if t <= 26)
    with TemporaryDirectory(prefix="xxiii-math-") as tmp:
        folder = Path(tmp)
        # Import only the raw supply constructor from the older standalone scanner.
        prefix = (
            Path(old.a.__file__)
            .with_suffix(".cpp")
            .read_text()
            .split("#ifdef XX_MIXED", 1)[0]
        )
        includes, setup = prefix.split("int main() {")
        (folder / "projection.h").write_text(includes)
        (folder / "supply.h").write_text(setup)
        source = Path(__file__).with_suffix(".cpp").read_text()
        (folder / "walsh.cpp").write_text(source)
        exe = old.a.build(tmp, "walsh", folder)
        panel = folder / "inputs"
        with panel.open("w") as out:
            print(len(names), len(lib), len(plans), file=out)
            for v in names:
                print(*v, file=out)
            for b in lib:
                print(len(b.deps), file=out)
                for w, deps in b.deps.items():
                    print(ids[w], deps, file=out)
            for t, req in plans:
                print(t, len(req), *req, file=out)
        with panel.open() as inp:
            raw = check_output([exe], stdin=inp, text=True).splitlines()
        controls = []
        for mode in ("", "#define UNTHINNED\n"):
            (folder / "control.cpp").write_text("#define CONTROL\n" + mode + source)
            exe = old.a.build(tmp, "control", folder)
            with panel.open() as inp:
                comp = check_output([exe], stdin=inp, text=True).splitlines()
            controls.append([list(map(int, r.split()[:2])) for r in comp[1:]])
        assert [x[0] for x in controls[0]] == [x[0] for x in controls[1]]
    rows = []
    for line in raw[1:]:
        score, count, tested, attempts, *witness = map(int, line.split())
        if witness:
            p, arm, tail, *ids0 = witness
            assert plans[-1 - p][0] == tail
            witness = [arm, tail, plans[-1 - p][1], ids0]
        rows.append([score, count, tested, attempts, witness])
    return dict(
        arms=len(lib),
        names=len(names),
        boundaries=sum(counts.values()),
        unique=len(best),
        retained=len(plans),
        supplies=list(map(int, raw[0].split())),
        scores=rows,
        controls=controls,
    )


def budgets():
    # Charge all live work on both arms before the two suffixes.
    # Numbers bound 56 - (short score + long score), on each arm together.
    rows = []
    for mode, caps in (
        ("same", [9, 7, 5, 3, 0]),
        ("opposite", [8, 7, 5, 3, 0]),
        ("alternating", [9, 7, 5, 2]),
    ):
        for credits, cap in enumerate(caps):
            threshold = 10 - 2 * credits
            assert cap < threshold
            rows.append([mode, credits, cap, threshold])
    return rows


def run(times, inputs):
    result = scan()
    assert [r[0] for r in result["scores"]] == [26, 99, 24, 26, 99, 99, 25, 24, 99]
    result["examples"] = circuits()
    result["minimum"] = old.replay(x.library(), True)
    result["bounds"] = budgets()
    return result
