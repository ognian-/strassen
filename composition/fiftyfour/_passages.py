"""Bit-exact two-length file layouts and independent random readers."""

from math import comb
from struct import pack, unpack_from

from ..fiftythree._packing import fits, join, signed


def family(a, b, n, k):
    assert 0 < a <= b <= n and 0 < k <= n < 65536
    m = k - 1
    if a == b:
        assert 0 < n - m * a <= a
        return [(0, 1)]
    start = n - m * a
    return [(r, comb(m, r)) for r in range(m + 1) if 0 < start - (b - a) * r <= b]


def rank(a, b, n, plan):
    L = [i for i, (h, *_) in enumerate(plan[:-1]) if h != a]
    assert all(plan[i][0] == b for i in L)
    k = len(plan)
    S = family(a, b, n, k)
    assert len(L) in dict(S)
    t = sum(z for r, z in S if r < len(L)) + sum(comb(j, i) for i, j in enumerate(L, 1))
    C = sum(z for r, z in S)
    assert t < C
    return C, (C - 1).bit_length(), t


def restore(a, b, n, k, t):
    S = family(a, b, n, k)
    for r, z in S:
        if t < z:
            break
        t -= z
    else:
        raise ValueError
    v = 0
    j = k - 2
    for i in range(r, 0, -1):
        while comb(j, i) > t:
            j -= 1
        t -= comb(j, i)
        v |= 1 << j
        j -= 1
    assert t == 0
    return v


def encode(X, L, mode):
    a, b, _, plan = L
    n = len(X)
    k = len(plan)
    _C, bits, t = rank(a, b, n, plan)
    buf = bytearray(pack("<HHHH", a, b, n, k))
    D = bytearray()
    hot = t.to_bytes((bits + 7) // 8, "little")
    i = long = 0
    for j, (h, u, v, c) in enumerate(plan):
        off = (len(buf) - 8) // 8
        assert off < 65536
        D += pack("<HB", off, 16 * u + v)
        flag = int(h == b and a != b and j + 1 < k)
        if mode == "inline":
            assert long < 128
            D.append(2 * long + flag)
        elif mode == "pinned":
            D.append(hot[j] if j < len(hot) else 0)
        else:
            assert mode == "compact"
        E = 0
        data = 0
        for ell, (x, y, *_) in enumerate(X[i : i + h]):
            if not fits(x, y, u, v):
                data |= join(x, y, 10, 12) << (h * (u + v) + 22 * E)
                x, y = -(1 << (u - 1)), E
                E += 1
            data |= join(x, y, u, v) << (ell * (u + v))
        assert E == c <= 2**v
        buf += data.to_bytes(8 * ((h * (u + v) + 22 * c + 63) // 64), "little")
        i += h
        long += flag
    assert i == n
    if mode == "compact":
        D += hot
    buf += D
    return bytes(buf)


def decoder(data, mode):
    a, b, n, k = unpack_from("<HHHH", data)
    inline = mode == "inline"
    C = sum(z for r, z in family(a, b, n, k))
    bits = (C - 1).bit_length()
    warm = (bits + 7) // 8
    stride = 3 if mode == "compact" else 4
    idx = len(data) - k * stride - (warm if stride == 3 else 0)
    assert idx % 8 == 0
    opening = [(0, 8)]
    if not inline:
        if mode == "compact":
            t = int.from_bytes(data[idx + k * 3 :], "little")
            if warm:
                opening.append((idx + k * 3, warm))
        else:
            t = 0
            for i in range(warm):
                p = idx + 4 * i + 3
                t |= data[p] << (8 * i)
                opening.append((p, 1))
        mask = restore(a, b, n, k, t)
    else:
        t = mask = None

    def read(i):
        assert 0 <= i < n
        spans = []
        comparisons = 0
        if a == b:
            j = i // a
            z = j * a
            flag = 0
        else:
            lo = 0
            hi = k
            saved = None
            while lo + 1 < hi:
                j = (lo + hi) // 2
                comparisons += 1
                if inline:
                    p = idx + stride * j
                    rec = unpack_from("<HBB", data, p)
                    spans.append((p, 4))
                    number, flag = divmod(rec[-1], 2)
                else:
                    number = (mask & ((1 << j) - 1)).bit_count()
                z = j * a + (b - a) * number
                if i < z:
                    hi = j
                else:
                    lo = j
                    if inline:
                        saved = rec
            j = lo
            if inline:
                if saved is None:
                    saved = unpack_from("<HBB", data, idx)
                    spans.append((idx, 4))
                number, flag = divmod(saved[2], 2)
                assert j or not number
            else:
                number = (mask & ((1 << j) - 1)).bit_count()
                flag = mask >> j & 1
            z = j * a + (b - a) * number
        if inline and a != b:
            off, width = saved[:2]
        else:
            p = idx + j * stride
            off, width = unpack_from("<HB", data, p)
            spans.append((p, stride))
        h = n - z if j + 1 == k else (b if flag else a)
        u, v = divmod(width, 16)
        assert 0 <= i - z < h

        def fetch(q, x, y):
            pos, r = divmod(q, 8)
            start = 8 + 8 * off + pos
            size = (x + y + r + 7) // 8
            assert start + size <= idx
            spans.append((start, size))
            t = int.from_bytes(data[start : start + size], "little") >> r
            return signed(t, x), signed(t >> x, y)

        x, y = fetch((i - z) * (u + v), u, v)
        if x == -(1 << (u - 1)):
            x, y = fetch(h * (u + v) + 22 * (y % 2**v), 10, 12)
        return x, y, spans, comparisons

    return [idx, C, bits, t, opening], read
