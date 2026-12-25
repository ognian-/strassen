"""Minimum redirect changes at each state budget up to the no-edit point."""

from ._installs import scenarios, solve


def point(I, b, full):
    z = solve(I, b, 0, full)
    if z:
        return z, [[0, True]]
    h = solve(I, b, None, full)
    tests = [[0, False], [None, bool(h)]]
    if not h:
        return None, tests
    lo = 0
    hi = len(h[1])
    assert hi
    while lo + 1 < hi:
        k = (lo + hi) // 2
        q = solve(I, b, k, full)
        tests.append([k, bool(q)])
        if q:
            hi = len(q[1])
            h = q
        else:
            lo = k
    assert len(h[1]) == lo + 1
    return h, tests


def work(job):
    I, full = job
    records = []
    for b in range(1010, 1031):
        H, T = point(I, b, full)
        records.append([b, H, T])
        if H and not H[1]:
            return records
    raise AssertionError


def run(times, inputs):
    from multiprocessing import Pool

    Q = list(scenarios())
    with Pool(5) as pool:
        K = pool.map(work, [(I, v) for I in Q for v in (False, True)], chunksize=1)
    return [[I, K[2 * i], K[2 * i + 1]] for i, I in enumerate(Q)]
