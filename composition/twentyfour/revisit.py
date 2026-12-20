"""One continuation per surviving original with an unresolved lower pair."""

from .common import ARCHIVE, batch, get


def eligible(inputs):
    opened = get("ledger")["sampled_open9"]
    for folder, p in [(ARCHIVE, "backfill"), (ARCHIVE, "lower"), (inputs, "lower")]:
        forced = {
            (k, r[0]) for k, v in get("forced", folder).items() for r in v if not r[1]
        }
        for k, v in get(p, folder).items():
            for m, why, _, low, direct, *_ in v:
                if not why and low > direct and (k, m) in forced:
                    assert folder != ARCHIVE or m in opened[k]
                    yield k, m


def run(times, inputs):
    jobs = [(k, [m, 2]) for k, m in eligible(inputs)]
    rows = batch("matrix", jobs, times, 6)
    assert all(r[2] >= 0 for v in rows.values() for r in v)
    return rows
