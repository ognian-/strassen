"""Two explicit odd lifts of each contact label. Record first descent separately."""

from .common import old


def word(k):
    n = k
    t = 0
    while n % 2 == 0:
        t += 1
        n //= 2
    z = n
    seq = []
    while z > 1 and len(seq) < 1024:
        x = 3 * z + 1
        a = (x & -x).bit_length() - 1
        seq.append(a)
        z = x >> a
        if z < n:
            break
    assert z < n or z == 1
    return [t, n, seq, z]


def run(times, inputs):
    rows = []
    for c, prev, at, L, *_ in old("collatz")["rows"]:
        for k in L:
            a, b = word(k), word(k + 2187)
            # Alternate odd representatives 2k+1 and 2(k+2187)+1.
            u, v = word(2 * k + 1), word(2 * (k + 2187) + 1)
            rows.append([at, k, a, b, u, v, a[2] == b[2], u[2] == v[2]])
    return rows
