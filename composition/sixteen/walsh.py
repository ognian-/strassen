"""One mixed parent used before the ordinary Walsh crossings."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from ..nine.matrix import build
from ..twelve import walsh as x


def illustrate(lib, plan, left_id, r, u, v):
    a, e, c = plan
    q = x.Program(16)
    inputs = []
    for side, (h, missing) in enumerate(((left_id, v), (r, u))):
        arm = lib[h]
        needed = set(x.interface(lib[a], c)) - {missing}
        needed.update(x.signed(tuple(i + s * j for i, j in zip(u, v)))[1] for s in (1, -1))
        env = {k: 8 * side + k + 1 for k in range(8)}
        x.emit(q, arm, env, arm.request(needed))
        inputs.append({w: env[arm.address[w]] * arm.wire[arm.address[w]][0] for w in needed})
    left, right = inputs
    cross = q.add(left[u], right[v])

    def correction(arm, vec):
        s, w = x.signed(vec)
        return s * arm[w]

    outputs = []
    for s in (1, -1):
        env = {}
        for j in x.indices(c):
            d, w = lib[a].wire[j]
            if w == u:
                y = q.add(cross, correction(right, tuple(s * i - j for i, j in zip(u, v))))
            elif w == v:
                y = q.add(s * cross, correction(left, tuple(j - s * i for i, j in zip(u, v))))
            else:
                y = q.add(left[w], s * right[w])
            env[j] = d * y
        x.emit(q, lib[a], env, ((1 << len(lib[a].p.ops)) - 1) & ~(e >> 8))
        outputs.extend(env[abs(j) - 1] * (1 if j > 0 else -1) for j in lib[a].p.outputs)
    q.outputs = [q.scale(t, 1) for t in outputs]
    q.check()
    return dict(
        plan=plan,
        left=left_id,
        right=r,
        u=u,
        v=v,
        cross=cross,
        operations=q.ops,
        outputs=q.outputs,
        cost=len(q.ops) - 16,
    )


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
    ordinary, best, count, both, common, cost, p, left_id, r, u, v = result
    out = illustrate(lib, plans[p], left_id, r, names[u], names[v])
    if cost != out["cost"]:
        raise ArithmeticError("price")
    return dict(
        boundaries=len(plans),
        ordinary=ordinary,
        projected=best,
        checks=count,
        both=both,
        common=common,
        witness=out,
    )
