"""Share a helper's orientation once per participating child clade."""

from ..thirtytwo.stems import problems, load
from .common import get


def run(times, inputs):
    load()
    out = {}
    for mode, panel in get("sites").items():
        designs = next(z for k, z in panel["solutions"] if z)
        active = sorted({i for g, _ in designs for i in g})
        box, keys, sites, expected, calc = list(problems(mode))[-1]
        assert box == 125
        children = calc(tuple(sites.index(i) for i in active), True)
        values = [sorted(set(tuple(v) for v in group)) for group in children]
        rows = []
        for g, bill in designs:
            table = []
            for test in (lambda x, b: x == b, lambda x, b: x & b):
                clades = [
                    [
                        sorted(
                            {
                                j
                                for j, group in enumerate(values)
                                if any(test(v[active.index(i)], b) for v in group)
                            }
                        )
                        for b in [1, 2, 4, 8]
                    ]
                    for i in g
                ]
                table.append([[len(set().union(*col)) for col in zip(*clades)], clades])
            rows.append([g, bill, table])
        out[mode] = dict(sites=active, states=values, charges=rows)
    return out
