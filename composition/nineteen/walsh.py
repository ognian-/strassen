"""Three early mixed gates before ordinary Walsh crossings."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build
from ..twelve import walsh as x


def replay(lib):
    i = min(range(len(lib)), key=lambda i: len(lib[i].p.ops))
    arm = lib[i]
    best = x.compose(lib, [(i, 255, 255)] * 2, (i, i))
    q = x.Program(16)
    # Use one certified raw gate from the same producer on each arm.
    if arm.p.ops[0] != (-1, 2, 0):
        raise ArithmeticError("raw difference")
    dx, dy = q.add(-1, 2), q.add(-9, 10)
    first = q.add(1, 9)
    middle = q.add(first, dx)
    last = q.add(middle, dy)
    plus = [first, last, *(q.add(j + 1, j + 9) for j in range(2, 8))]
    out = []
    for wires in (plus, [q.add(j + 1, -9 - j) for j in range(8)]):
        env = dict(enumerate(wires))
        x.emit(q, arm, env, (1 << len(arm.p.ops)) - 1)
        out.extend(env[abs(j) - 1] * (1 if j > 0 else -1) for j in arm.p.outputs)
    q.outputs = [q.scale(t, 1) for t in out]
    q.check()
    return best, dict(price=len(q.ops) - 16, ops=q.ops, outputs=q.outputs, ledger=q.ledger())


def run(times, inputs, directory=Path(__file__).parent, emit=replay):
    lib = x.library()
    names = sorted({w for a in lib for w in a.address})
    ids = {v: j for j, v in enumerate(names)}
    plans = []
    with TemporaryDirectory() as d:
        exe = build(d, "walsh", directory)
        body = Path(d) / "plans"
        with open(body, "w") as f:
            for v in names:
                print(*v, file=f)
            for a in lib:
                print(len(a.deps), file=f)
                for w, deps in a.deps.items():
                    print(ids[w], deps, file=f)
            for j, a in enumerate(lib):
                for e, c in x.boundaries(a.p):
                    need = x.interface(a, c)
                    plans.append((j, e, c))
                    print(x.tail(a, e, c), len(need), *(ids[w] for w in need), file=f)
        args = f"{len(names)} {len(lib)} {len(plans)}\n" + body.read_text()
        result = list(map(int, check_output([exe], input=args, text=True).split()))
    ordinary, example = emit(lib)
    return dict(
        boundaries=len(plans),
        raw=len(lib),
        scores=list(zip(result[::2], result[1::2])),
        ordinary=ordinary,
        example=example,
    )
