"""Four mixed Walsh gates, three raw roots followed by one dependent gate."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nineteen import walsh as a

x = a.x


def replay(lib, mixed):
    h = min(range(len(lib)), key=lambda i: len(lib[i].p.ops))
    arm = lib[h]
    q = x.Program(16)
    assert arm.p.ops[0] == (-1, 2, 0)
    if not mixed:
        dx = q.add(-1, 2)
        dy = q.add(-9, 10)
    r = q.add(1, 9)
    s = q.add(1, -9)
    u = q.add(2, 10 if mixed else -10)
    v = q.add(-r, u) if mixed else q.add(r, dy)
    plus = {0: r, 1: u if mixed else q.add(v, dx)}
    minus = {0: s, 1: q.add(2, -10) if mixed else u}
    out = []
    for sign, env in ((1, plus), (-1, minus)):
        env.update({j: q.add(j + 1, sign * (j + 9)) for j in range(2, 8)})
        mask = (1 << len(arm.p.ops)) - 1
        if mixed and sign == 1:
            env[8] = v
            mask ^= 1
        x.emit(q, arm, env, mask)
        out.extend(env[abs(j) - 1] * (1 if j > 0 else -1) for j in arm.p.outputs)
    q.outputs = [q.scale(t, 1) for t in out]
    q.check()
    return dict(core=len(q.ops) - 16, ops=q.ops, outputs=q.outputs, ledger=q.ledger())


def survival():
    # Allow all possible scores satisfying the gate-count and omission bounds.
    # N is the number of unexcluded mixed parents per arm after direct credits.
    table = []
    for op in ("update", "sum"):
        for root in range(2 if op == "update" else 3):
            for dependent in (0, 1):
                matches = root + dependent
                if op == "sum":
                    rest = [4 - root] * 2
                else:
                    rest = [4 - 2 * root, 4 - matches]
                signed = op == "sum" and dependent
                score = []
                for x0 in range(24, 32):
                    for y0 in range(24, 32):
                        for delta in range(8):
                            if x0 + y0 + delta > 51 + matches:
                                continue
                            if any(
                                s < 28 - n or 2 * s + delta < 56 - n
                                for s, n in zip((x0, y0), rest)
                            ):
                                continue
                            score.append([x0, y0, delta])
                assert bool(score) == bool(signed)
                table.append([op, root, dependent, rest, score])
    return table


def run(times, inputs):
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
    with TemporaryDirectory(prefix="xxii-math-") as tmp:
        folder = Path(tmp)
        # Import only the raw supply constructor from the older standalone scanner.
        prefix = (
            Path(a.__file__)
            .with_suffix(".cpp")
            .read_text()
            .split("#ifdef XX_MIXED", 1)[0]
        )
        includes, setup = prefix.split("int main() {")
        (folder / "projection.h").write_text(includes)
        (folder / "supply.h").write_text(setup)
        source = Path(__file__).with_suffix(".cpp").read_text()
        (folder / "walsh.cpp").write_text(source)
        exe = a.build(tmp, "walsh", folder)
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
            exe = a.build(tmp, "control", folder)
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
        survival=survival(),
        update=replay(lib, False),
        sum=replay(lib, True),
    )
