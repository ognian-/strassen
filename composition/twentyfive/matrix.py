"""Reconsider each representative using every as yet untested first projection."""

from .common import XXIII, get, batch, group


def prepare(jobs, times, workers):
    raw = batch("matrix", jobs, times, workers)
    plan = {
        (k, m): (mode, list(zip(xs[::2], xs[1::2]))) for k, (m, mode, n, *xs) in jobs
    }
    result = {}
    for k, records in raw.items():
        out = result[k] = []
        for m, n, plant, *xs in records:
            mode, old = plan.pop((k, m))
            steps = []
            while xs:
                bad, i, u, c, low, pairs, visits, ext, dim = xs[:9]
                assert (i, u) not in old and bool(c) == bool(bad)
                steps.append([i, u, c, low, pairs, visits, ext, xs[9 : 9 + dim]])
                xs = xs[9 + dim :]
                assert not bad or not xs
            assert len(set((x[0], x[1]) for x in steps)) == len(steps)
            fail = int(bool(steps and steps[-1][2]))
            if not fail:
                assert len(steps) == (n if mode == 8 else min(n, 1))
            out.append([m, fail, n, plant, steps])
    assert not plan
    return result


def run(times, inputs):
    prev = [get("continue_span", XXIII)["rows"], get("matrix")]
    addresses = [{(k, r[0]): r[2:4] for k, v in x.items() for r in v} for x in prev]
    jobs = []
    for r in group("another_direction"):
        k, m = r["host"], r["mask"]
        jobs.append((k, [m, 8, 2, *addresses[0][k, m], *addresses[1][k, m]]))
    return prepare(jobs, times, 4)
