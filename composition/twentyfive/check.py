"""Independently replay both successful and failing same-leg attempts."""

from .common import get, batch, HERE


def same(panel, inputs, times):
    jobs = []
    for k, records in get(panel, inputs).items():
        for m, bad, n, plants, steps in records:
            for i, u, c, low, pairs, visits, ext, good in steps:
                jobs.append((k, [m, i, u, c, len(good), *good]))
    result = batch("span_check", jobs, times, 6, HERE.parent / "twentythree")
    assert len(jobs) == sum(map(len, result.values()))
    return result


def unforced(inputs, times):
    jobs = []
    for k, records in get("outer", inputs).items():
        for (
            m,
            bad,
            i,
            dual,
            visited,
            forced,
            pairs,
            cost,
            ext,
            plants,
            n,
            *tail,
        ) in records:
            assert bool(bad) == bool(dual)
            jobs.append((k, [m, i, dual, n, *tail[:n], len(tail[n:]) // 5, *tail[n:]]))
    return batch("independent", jobs, times, 4)


def run(times, inputs):
    result = {
        panel: same(panel, inputs, times.setdefault(panel, {}))
        for panel in ["matrix", "revisit"]
    }
    result["outer"] = unforced(inputs, times.setdefault("outer", {}))
    return result
