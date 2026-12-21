"""Generate both necessary lists afresh at a common enlarged ceiling."""

from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory

from .ceiling import blind_source
from .common import HERE, get
from .last import build, check_output, payload
from .representations import compiled, prefix, scan, tables
from .strong import EDITS


def extend(inputs, budget, cap):
    # Partial pre-edit prefixes need a fresh scan. The other width
    # comparisons were already made through budget 303.
    assert 100 < budget <= 303
    v = get("representations", inputs)
    b = get("boundary", inputs)
    _, _, laws = tables()
    data = "\n".join(" ".join(map(str, t)) for l in laws for t in l)
    with TemporaryDirectory() as d:
        blind = compiled(d, blind_source(budget + 1), "blind")
        odd = compiled(d, prefix(False, budget + 1), "odd")
        exe = build(d, "joint_orders", HERE)

        def one(i):
            pre = scan(blind, i, laws[0], True)
            extra = scan(odd, i, laws[1])
            sets = [
                [r[2:] for r in v[i]["post"] if r[0] == s and r[1] <= budget]
                for s in (1, 0)
            ]
            sets[1].extend(r[2:] for r in b[i] if r[1] <= budget)
            sets.append(
                sorted({tuple(r[2:]) for r in v[i]["pre"] + pre if r[1] <= budget})
            )
            sets.append([r[2:] for r in extra if r[0] == 1])
            txt = check_output(
                [exe], text=True, input="\n".join(payload(budget, i, cap, data, sets))
            )
            rows = [list(map(int, r.split())) for r in txt.splitlines()]
            return dict(
                edit=i,
                initial=list(map(len, sets)),
                filtered=rows[0],
                work=rows[-1],
                unresolved=[r[1:] for r in rows[1:-1] if not r[0]],
                counts=[r[1:] for r in rows[1:-1] if r[0]],
            )

        with ThreadPoolExecutor(4) as pool:
            return dict(budget=budget, cap=cap, results=list(pool.map(one, EDITS)))


def run(times, inputs):
    return extend(inputs, 128, 150000)
