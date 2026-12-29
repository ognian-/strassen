"""Independent replay of complete jump-three and jump-five assignments."""

from tempfile import TemporaryDirectory

from .shelltwo import build, report


def run(times, inputs):
    with TemporaryDirectory() as d:
        exe = build(d)
        return [report(exe, r, b, t) for r, b, t in ((3, 1, 0), (5, 1, 0), (5, 2, 0))]
