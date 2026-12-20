"""An independent forced/spanning screen, including the sixteen Laderman controls."""

from pathlib import Path

from ..thirteen.matrix import survey
from .representatives import groups


def run(times, inputs):
    prev, todo = groups()
    jobs = [(k, [m]) for a, n, m, k in todo] + [(k, [m]) for k, m in prev]
    rows = survey("matrix", jobs, times, 4, Path(__file__).parent)
    out = {}
    for k, lines in rows.items():
        out[k] = [list(map(int, l.split())) for l in lines]
        assert [r[0] for r in out[k]] == [m for j, [m] in jobs if j == k]
    return out
