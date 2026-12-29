"""Vulnerable origin chords, raw gate accounting and repeat visits."""

from .nivenclock import U, duties, minimal, representatives, solve, table


def timetable(plain, tagged, allowance):
    # A hit mask also possible for an equal-origin pair requires full
    # coverage on the purchased product dates alone.
    return minimal(
        {
            ((M << 30 | M) << allowance) + (0 if M in tagged else (1 << allowance) - 1)
            for M in plain
        }
    )


def compress(core, T, loss):
    # If two dates solve the same obligations, one can always purchase
    # an earlier copy. Retain the earliest required number of copies.
    seen = {}
    keep = []
    for j in range(T):
        pattern = tuple(i for i, a in enumerate(core) if a >> j & 1)
        if pattern and seen.get(pattern, 0) <= loss:
            seen[pattern] = seen.get(pattern, 0) + 1
            keep.append(j)
    reduced = [sum(1 << i for i, j in enumerate(keep) if m >> j & 1) for m in core]
    out = solve(reduced, len(keep), loss)
    if out is None:
        return None
    return [keep[j - 1] + 1 for j in out]


def trades(plain, tagged, allowance, loss):
    core = timetable(plain, tagged, allowance)
    ports = {}

    def service(t):
        if t not in ports:
            w = compress(core, t + allowance, loss)
            if w is not None:
                m = sum(1 << (i - 1) for i in w)
                assert all((m & r).bit_count() > loss for r in core)
                w = [max(i - allowance, 0) for i in w]
            ports[t] = w
        return len(ports[t]) if ports[t] is not None else 1000

    def inside(t):
        m = service(t)
        assert m < 1000
        lo, hi = 0, t
        while hi - lo > 1:
            j = (lo + hi) // 2
            if service(j) > m:
                lo = j
            else:
                hi = j
        return [hi, ports[hi]]

    result = []
    t = 60 if loss else 30
    while t > 0 and service(t) < 1000:
        u, path = inside(t)
        result.append([u, path])
        t = u - 1
    return result[::-1]


def run(times, inputs):
    records = table()
    masks = []
    for A, orbit in representatives():
        X, Y = (records(n, A) for n in (21, 22))
        plain = duties(X, Y, 2)
        tagged = duties(X, Y, 1)
        reverse = {
            sum(1 << ((-j - 2) % 30) for j in range(30) if v >> j & 1) for v in plain
        }
        assert reverse == set(plain)
        arcs = [i for i in range(8) if tuple(sorted((U * 2)[i : i + len(A)])) in orbit]
        schedules = []
        for l in (0, 1):
            for allowance in range(l + 2):
                paths = trades(plain, tagged, allowance, l)
                schedules.append([l, allowance, paths])
        masks.append([A, len(orbit), arcs, len(plain), len(tagged), schedules])
    return masks
