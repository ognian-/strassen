from ..thirtythree import transport as t
from ..thirtyfour.transport import library
from .common import get
from itertools import product


def run(times, inputs):
    def audit(groups):
        layer = []
        logs = []
        for key, front in get("transport")["menus"]:
            choices = []
            for n, c, h, code in front:
                choices.append([n, c, h, code])
                if key[1] != 170892:
                    continue
                g = groups[tuple(key)]
                V = sorted(
                    {x for _, (x, _, _) in g}
                    | {x for _, (_, q, _) in g for a, b in q for x in (a, b)}
                )
                raw = t.reduce(t.or_, (a | b for _, a, b in code))
                bits = [1 << i for i in range(raw.bit_length()) if raw >> i & 1]

                def sig(x):
                    return tuple(bool(v & x) for v in V)

                columns = [1 << i for i in range(max(v.bit_length() for v in V))]
                sets = [[x for x in columns if sig(x) == sig(z)] for z in bits]
                supports = set()
                for vals in product(*sets):
                    if len(set(vals)) < n:
                        continue
                    m = sum(vals)
                    if m in supports:
                        continue
                    supports.add(m)

                    def sub(a):
                        return sum(x for z, x in zip(bits, vals) if z & a)

                    fresh = [[u, sub(a), sub(b)] for u, a, b in code]
                    for u, a, b in fresh:
                        for i, (_, (_, _, check)) in enumerate(g):
                            if u >> i & 1:
                                check([a, b])
                    if m != raw:
                        choices.append([n, c, h, fresh])
                logs.append([key, bits, sets, sorted(supports)])
            layer.append([key, dict(front=choices)])
        return dict(proofs=logs, **library([layer]))

    return t.run(times, inputs, audit)
