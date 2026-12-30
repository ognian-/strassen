"""Repeat a smaller, periodic price envelope with phase-aware bank equality."""

from tempfile import TemporaryDirectory

from .preview import G, build, replay, trial


def run(times, inputs):
    jobs = [(4, 1, 2, 30)]
    with TemporaryDirectory() as d:
        [out] = replay(trial(build(d), G, jobs), jobs)
    assert out["rate"] == [7, 4]
    assert all(r[1] == r[2] == 2 * r[0] - r[0] // 4 for r in out["records"])
    return out
