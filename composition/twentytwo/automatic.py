"""Identify the windows which the full nested test provably cannot exclude."""

from pathlib import Path

from .matrix import panels, survey


def run(times, inputs):
    tasks = [(k, v[i : i + 15]) for k, v in panels().items() for i in range(0, len(v), 15)]
    data = survey("automatic", tasks, times, 6, Path(__file__).parent)
    return {k: [list(map(int, l.split())) for l in lines] for k, lines in data.items()}
