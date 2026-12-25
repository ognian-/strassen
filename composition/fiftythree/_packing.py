"""Block lengths, escape widths and prices for uniformly addressed reads."""

from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

FORMATS = [
    (9, 64, 0, 0),
    (9, 24, 0, 0),
    (9, 22, 0, 0),
    (6, 24, 0, 0),
    (6, 24, 1, 0),
    (6, 22, 1, 0),
    (6, 24, 1, 1),
    (6, 24, 1, 8),
    (6, 24, 1, 64),
]


def optimal(streams):
    lines = []
    for L in streams.values():
        lines.append(f"{len(L)} {len(FORMATS)}")
        for d, w, a, f in FORMATS:
            assert not f or w % 8 == 0
            lines.append(f"{d} {w} {a} {f}")
        for a, b, _ in L:
            assert -512 < a < 512 and -2048 <= b < 2048
            lines.append(f"{a} {b}")
    with TemporaryDirectory() as d:
        target = Path(d) / "blocks"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("blocks.cpp"),
                "-o",
                target,
            ]
        )
        raw = check_output([target], input="\n".join(lines) + "\n", text=True)
    data = [list(map(int, l.split())) for l in raw.splitlines()]
    assert len(data) == len(streams) * len(FORMATS)
    return {
        k: data[i * len(FORMATS) : (i + 1) * len(FORMATS)]
        for i, k in enumerate(streams)
    }


def spans(w, i):
    q, u = divmod(w * i, 8)
    return q, (u + w + 7) // 8, u


@cache
def traffic(w, n):
    t, k = divmod(n, 8)
    return sum((t + (j < k)) * spans(w, j)[1] for j in range(8))


def choices(d, asym):
    return [
        (u, v) for u in range(1, 13) for v in range(1, 13) if u == v or asym and u <= 10
    ]


def fits(a, b, u, v):
    U, V = 1 << (u - 1), 1 << (v - 1)
    return -U < a < U and -V <= b < V


def offer(u, v, k, n, d, w, fee):
    bits = 8 * (d + ((u + v) * n + 7) // 8) + k * w
    gas = n * (14 + d) + traffic(u + v, n) + k * (7 + w // 8)
    return 8 * bits + fee * gas, k, u, v


def schedule(L, job, length, legacy=False):
    import numpy as np

    d, w, asym, fee = job
    x, y, _ = np.asarray(L).T
    sizes = range(0, len(L), length)
    allowed = [(j, j) for j in range(8, 13)] if legacy else choices(d, asym)
    rows = [[] for _ in sizes]
    for u, v in allowed:
        bad = (abs(x) >= (1 << (u - 1))) | (y < -(1 << (v - 1))) | (y >= (1 << (v - 1)))
        for j, k in enumerate(np.add.reduceat(bad, sizes)):
            if k <= 1 << v:
                rows[j].append(
                    offer(u, v, int(k), min(length, len(L) - sizes[j]), d, w, fee)
                )
    return [min(q, key=lambda t: (t[0], -t[2])) if legacy else min(q) for q in rows]


def join(a, b, u, v):
    return (a & ((1 << u) - 1)) | ((b & ((1 << v) - 1)) << u)


def encode(L, job, length, plan):
    from struct import pack

    d, w, _, _ = job
    n = len(L)
    index = bytearray()
    payload = bytearray()
    extra = bytearray()
    count = carry = offset = 0
    side = 10 if w != 64 else 32
    for j, (_, k, u, v) in enumerate(plan):
        base = len(payload)
        first = count
        if d == 9:
            assert u == v
            index += pack("<IIB", base, first, u)
        else:
            index += base.to_bytes(3, "little") + pack("<HB", first, 16 * u + v)
        block = L[j * length : (j + 1) * length]
        bits = 0
        for i, (a, b, _) in enumerate(block):
            if not fits(a, b, u, v):
                carry |= join(a, b, side, w - side) << offset
                offset += w
                while offset >= 8:
                    extra.append(carry & 255)
                    carry >>= 8
                    offset -= 8
                a, b = -(1 << (u - 1)), count
                count += 1
            bits |= join(a, b, u, v) << (i * (u + v))
        assert count - first == k <= 1 << v
        payload += bits.to_bytes((len(block) * (u + v) + 7) // 8, "little")
    if offset:
        extra.append(carry)
    meta = pack("<HHB", length, n, FORMATS.index(job)) + len(payload).to_bytes(
        3, "little"
    )
    return bytes(meta + index + payload + extra)


def signed(a, u):
    return (a & ((1 << (u - 1)) - 1)) - (a & (1 << (u - 1)))


def decoder(data):
    from struct import unpack_from

    length, n, tag = unpack_from("<HHB", data)
    d, w, _, _ = FORMATS[tag]
    body = 8 + d * ((n + length - 1) // length)
    end = body + int.from_bytes(data[5:8], "little")
    side = 10 if w != 64 else 32

    def read(i):
        assert 0 <= i < n
        j, r = divmod(i, length)
        p = 8 + j * d
        if d == 9:
            base, first, u = unpack_from("<IIB", data, p)
            v = u
        else:
            base = int.from_bytes(data[p : p + 3], "little")
            first, t = unpack_from("<HB", data, p + 3)
            u, v = divmod(t, 16)
        q, m, o = spans(u + v, r)
        q += base + body
        z = int.from_bytes(data[q : q + m], "little") >> o
        a, b = signed(z, u), signed(z >> u, v)
        spans0 = ((p, d), (q, m))
        if a == -(1 << (u - 1)):
            k = first + ((b - first) & ((1 << v) - 1))
            s, m, o = spans(w, k)
            s += end
            z = int.from_bytes(data[s : s + m], "little") >> o
            a, b = signed(z, side), signed(z >> side, w - side)
            spans0 += ((s, m),)
        return a, b, spans0

    return read
