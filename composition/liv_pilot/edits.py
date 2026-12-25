"""Observation classes along LIII's fixed 32-record Jones line."""

from math import isqrt
from string import ascii_lowercase

from ..residuals import almost, constraints


def base(j):
    point = dict(zip(ascii_lowercase, almost(True)))
    point.update(o=0, u=0, c=j)
    return point


def read(env):
    return constraints(tuple(env[k] for k in ascii_lowercase))


def changes(start, radius):
    """L1 endpoints on (a,d,n,u,x,y) with u positive."""

    def generate(values, left):
        i = len(values)
        if i == len(start):
            yield values, radius - left
            return
        x = start[i]
        for y in range(max(int(i == 3), x - left), x + left + 1):
            yield from generate(values + (y,), left - abs(x - y))

    yield from generate((), radius)


def record(values, shift):
    return [*values, shift]


def replay(i, rec):
    env = base(i)
    for k, value in zip("adnuxyc", rec):
        env[k] = value if k != "c" else i + value
    assert min(env.values()) >= 0
    q = read(env)
    assert q[4] != 0  # every retained test is still on the same failed face
    return q[10]


def run(radius=10):
    sample = base(0)
    origin = tuple(sample[k] for k in "adnuxy")
    mask = [(j + 1, None) for j in range(32)]  # singleton by the next illegal decrement
    sign = [(j, None) for j in range(32)]  # cuts before j, unused slot 0
    count = 0
    for v, bill in changes(origin, radius):
        count += 1
        a, d, n, u, x, y = v
        V = ((a + u * u * (u * u - a)) ** 2 - 1) * (n + 4 * d * y) ** 2 + 1
        if V < 0:
            continue
        r = isqrt(V)
        t = (r - x) // u
        if t >= 0 and (x + u * t) ** 2 == V:
            for j in range(32):
                cost = bill + abs(t - j)
                if cost < mask[j][0]:
                    mask[j] = (cost, record(v, t - j))
        for l in (t, t + 1):
            if l >= 1 and (x + u * (l - 1)) ** 2 <= V <= (x + u * l) ** 2:
                for j in range(1, 32):
                    cost = bill + abs(l - j)
                    if cost < sign[j][0]:
                        sign[j] = (cost, record(v, l - j))
    assert max(x for x, _ in mask + sign) <= radius
    for is_sign, data in enumerate((mask, sign)):
        for j, (cost, rec) in enumerate(data):
            if rec is None:
                assert cost == j + 1 - is_sign
                continue
            assert cost == sum(abs(x - y) for x, y in zip((*origin, 0), rec))
            if is_sign:
                a, b = replay(j - 1, rec), replay(j, rec)
                assert a >= 0 >= b and a > b
            else:
                assert replay(j, rec) == 0
                assert all(
                    replay(i, rec) != 0
                    for i in range(32)
                    if i != j and i + rec[-1] >= 0
                )
    baseline = read(sample)
    for j in range(32):
        assert read(base(j)) == baseline
        assert read(base(j) | {"u": 1})[10] == -j * (j + 2)
    return {
        "order": "a d n u x y delta_c",
        "radius": radius,
        "projected": count,
        "mask": mask,
        "sign": sign[1:],
        "masks": [min(32, 1 + sum(d <= h for d, _ in mask)) for h in range(radius + 1)],
        "signs": [1 + sum(d <= h for d, _ in sign[1:]) for h in range(radius + 1)],
    }
