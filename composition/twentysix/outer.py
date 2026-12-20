"""Test paired bases in all three pairs of legs on the unforced queue."""

from .common import get, batch, XXIV, group


def bases():
    return {
        (k, r[0], r[2]): r[10 : 11 + r[10]]
        for data in [get("outer", XXIV), get("outer")]
        for k, rows in data.items()
        for r in rows
        if not r[1]
    }


def run(times, inputs):
    b = bases()
    jobs = []
    for r in group("no_forced_direction"):
        k, m = r["host"], r["mask"]
        jobs.append((k, [m, -1, 0, *sum((b[k, m, i] for i in range(3)), [])]))
    assert len(jobs) == 664
    return batch("cross", jobs, times, 4)
