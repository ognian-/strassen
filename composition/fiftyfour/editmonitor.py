"""Exact memory needed to report exceptions from executed instructions."""

from ..fortyseven.common import get
from ._editmonitor import example
from ._warmplans import source


def run(times, inputs):
    game, _ = source()
    _, L = get("changes", inputs)
    out = []
    for t, X in [(2, [512, 784]), (3, [None]), (4, [None])]:
        blocks = [example(game, L, t, x) for x in X]
        assert all(blocks)
        assert len({(tuple(B[1]), B[2]) for B in blocks}) == 1
        readings = {}
        for i, path, x, rows in blocks:
            assert not x & 768
            for instr, z, totals, (code, units), word in rows:
                warm = instr[-1] & 3
                due = t > 2 or not (instr[0] >> 2) & 256
                cold = not z & warm
                assert code == 2 * due + 4 * cold and units == int(due) + int(cold)
                readings.setdefault(tuple(instr), {})[z] = code
        values = {(v[1], v[2]) for v in readings.values()}
        assert len(values) == len(readings) == (8 if t == 2 else 4)
        out.append([t, len(values), blocks])
    return out
