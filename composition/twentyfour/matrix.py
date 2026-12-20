"""Second forced leg of each unresolved forced representative."""

from .common import batch, group


def run(times, inputs):
    jobs = [(r["host"], [r["mask"], 1]) for r in group("another_direction")]
    return batch("matrix", jobs, times, 6)
