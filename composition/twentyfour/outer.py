"""An initial span with forced continuations on all unforced cases."""

from .common import batch, group


def run(times, inputs):
    jobs = [(r["host"], [r["mask"]]) for r in group("no_forced_direction")]
    return batch("outer", jobs, times, 3)
