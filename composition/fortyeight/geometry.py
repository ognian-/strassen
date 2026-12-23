"""Outer boxes in the side parameter. Each coordinate is monotone separately."""

from ..fortysix.geometry import exclude, square


def scan(m):
    log = []
    fail = []

    def visit(a, b):
        try:
            t = exclude(square(m, a), 65536 if a == b else 1024, square(m, b))
        except AssertionError:
            if a == b:
                raise
            t = None
        if t and t[-1][1] < 0:
            log.append([a, b, t[-1]])
        elif a == b:
            fail.append([a, t])
        else:
            c = (a + b) // 2
            visit(a, c)
            visit(c + 1, b)

    visit(48, 96)
    from ..fortysix.geometry import expand, force

    while True:
        last = log[0][0] - 1
        for i in range(4):
            P = square(m, last)
            P = P[i:] + P[:i]
            for q in (P, [P[1], P[0], P[2], P[3]]):
                proof = force(q) or expand(q)
                if proof:
                    return {"intervals": log, "gaps": fail, "last": [last, proof, q]}
        finer = exclude(square(m, last), 262144)
        if finer[-1][1] >= 0:
            return {"intervals": log, "gaps": fail, "last": [last, None, q]}
        assert fail.pop()[0] == last
        log.insert(0, [last, last, finer[-1]])


def run(times, inputs):
    from multiprocessing import Pool

    anchors = [12, 14, 16, 18, 20]
    with Pool(5) as pool:
        return list(zip(anchors, pool.map(scan, anchors)))
