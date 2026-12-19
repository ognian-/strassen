"""Verify witnesses using two live new forms in one Walsh producer."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fourteen.walsh import altered
from ..nine.matrix import build
from ..twelve import walsh as x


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
        data = f"{len(names)} {len(plans)} {len(lib)}\n" + path.read_text()

        def job(j):
            return check_output([exe, str(j), "6"], input=data, text=True).splitlines()

        with ThreadPoolExecutor(6) as pool:
            parts = list(pool.map(job, range(6)))
    stats = list(map(sum, zip(*(map(int, v[0].split()) for v in parts))))
    result = [min(z, key=lambda line: int(line.split()[0])) for z in zip(*(v[1:] for v in parts))]
    out = {}
    for tag, line in zip(("any", "independent", "chain", "multiple"), result, strict=True):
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
    return dict(boundaries=len(plans), stats=stats, examples=out)
