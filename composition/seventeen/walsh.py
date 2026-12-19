"""Two raw mixed gates before ordinary Walsh crossings."""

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
    for h, v in enumerate(lib):
        pairs = [
            (j, a, b) for j, (a, b, t) in enumerate(v.p.ops) if not t and max(abs(a), abs(b)) <= 8
        ]
        if len(pairs) >= 2:
            break
    env = {k: k + 9 for k in range(8)}
    x.emit(q, v, env, sum(1 << j for j, _, _ in pairs[:2]))
    early = {}
    for j, a, b in pairs[:2]:
        sign = 1 if a > 0 else -1
        g = q.add(abs(a), -sign * (1 if b > 0 else -1) * (abs(b) + 8))
        early[abs(a) - 1] = (g, sign * env[8 + j])
    out = []
    for s in (1, -1):
        inputs = {
            k: q.add(*early[k]) if s == 1 and k in early else q.add(k + 1, s * (k + 9))
            for k in range(8)
        }
        x.emit(q, arm, inputs, (1 << len(arm.p.ops)) - 1)
        out.extend(inputs[abs(j) - 1] * (1 if j > 0 else -1) for j in arm.p.outputs)
    q.outputs = [q.scale(t, 1) for t in out]
    q.check()
    return best, dict(price=len(q.ops) - 16, raw=h, ops=q.ops, outputs=q.outputs, ledger=q.ledger())


def run(times, inputs):
    lib = x.library()
    names = sorted({w for a in lib for w in a.address})
    ids = {v: j for j, v in enumerate(names)}
    plans = []
    with TemporaryDirectory() as d:
        exe = build(d, "walsh", Path(__file__).parent)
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
    best, strong, pairs, both, low, *proof = result
    ordinary, example = replay(lib)
    out = dict(
        ordinary=ordinary,
        mixed=example,
        boundaries=len(plans),
        raw=len(lib),
        best=best,
        strong=strong if both else None,
        pairs=pairs,
        both=both,
        low=low,
    )
    if proof:
        p, h, v, w = proof
        out["example"] = [plans[p], h, names[v], names[w]]
    return out
