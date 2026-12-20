"""Independently test both unforced legs skipped in XXIV."""

from .common import get, batch


def run(times, inputs):
    jobs = [
        (k, [m, i])
        for k, v in get("outer").items()
        for m, bad, j, *_ in v
        for i in range(3)
        if i != j
    ]
    result = batch("outer", jobs, times, 3)
    assert {(k, r[0], r[2]) for k, v in result.items() for r in v} == {
        (k, m, i) for k, (m, i) in jobs
    }
    return result
