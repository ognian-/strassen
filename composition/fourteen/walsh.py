"""Allow the new form in any number of raw gates that can be reordered acyclically."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build
from ..twelve import walsh as x


def altered(arm, ops):
    p = x.Program(8)
    env = {i: i for i in range(9)}

    def read(j):
        return env[abs(j)] * (1 if j >= 0 else -1)

    pending = set(range(9, len(ops)))
    while pending:
        for i in sorted(pending):
            a, b, d = ops[i]
            if abs(a) in env and abs(b) in env:
                env[i] = p.scale(read(a), d) if d else p.add(read(a), read(b))
                pending.remove(i)
                break
        else:
            raise ArithmeticError("cycle")
    p.outputs = [read(j) for j in arm.p.outputs]
    v = x.Arm(p)
    if any(v.wire[env[i] - 1] != w for i, w in enumerate(arm.wire, 1)):
        raise ArithmeticError("rewrite")
    return v


def run(times, inputs):
    lib = x.library()
    names = sorted({v for a in lib for v in a.address})
    ids = {v: j for j, v in enumerate(names)}
    plans = []
    with TemporaryDirectory() as d:
        exe = build(d, "walsh", Path(__file__).parent)
        path = Path(d) / "data"
        with open(path, "w") as f:
            for v in names:
                print(*v, file=f)
            for i, a in enumerate(lib):
                for e, c in x.boundaries(a.p):
                    need = x.interface(a, c)
                    plans.append((i, e, c))
                    print(x.tail(a, e, c), len(need), *(ids[v] for v in need), file=f)
            for arm in lib:
                print(len(arm.wire), *(s * (ids[v] + 1) for s, v in arm.wire), file=f)
                for op in arm.p.ops:
                    print(*op, file=f)
        result = check_output(
            [exe], input=f"{len(names)} {len(plans)} {len(lib)}\n" + path.read_text(), text=True
        ).splitlines()
    out = {}
    for tag, line in zip(("any", "old", "refed", "multiple"), result[1:], strict=True):
        cost, j, i, count, *data = map(int, line.split())
        if j < 0:
            continue
        plan = plans[j]
        ops = [tuple(data[k : k + 3]) for k in range(0, len(data), 3)]
        if ops[-1] == (0, 0, 0):
            ops.pop()
        v = altered(lib[i], ops)
        circuit = x.compose(lib + [v], [plan, plan], [len(lib)] * 2)
        if circuit["price"] != 2 * cost:
            raise ArithmeticError("price")
        out[tag] = dict(cost=cost, plan=plan, raw=i, live=count, ops=ops, circuit=circuit)
        forms = x.interface(lib[plan[0]], plan[2])
        ordinary = min(
            (a.request(forms).bit_count(), h)
            for h, a in enumerate(lib)
            if set(forms) <= a.address.keys()
        )
        out[tag]["single"] = x.compose(lib + [v], [plan, plan], [len(lib), ordinary[1]])
    return dict(boundaries=len(plans), stats=list(map(int, result[0].split())), examples=out)
