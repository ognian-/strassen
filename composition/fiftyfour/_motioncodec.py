"""Exact search with a separately implemented Python file writer and strict reader."""

import ctypes as ct
from itertools import pairwise

from ._motion import (
    ACCESS,
    MODELS,
    VALUES,
    WIDTHS,
    boundaries,
    forced_start,
    group,
    table,
)


def library(path):
    lib = ct.CDLL(path)
    buf, num = ct.c_char_p, ct.c_int
    lib.price.argtypes = [
        buf,
        num,
        num,
        num,
        num,
        buf,
        buf,
        num,
        num,
        ct.POINTER(ct.c_char),
    ]
    lib.lookup.argtypes = [buf, buf, buf, num, ct.POINTER(num), num, buf]
    lib.price.restype = lib.lookup.restype = ct.c_uint64
    return lib


def optimize(lib, data, t, w, access, policy):
    n = len(data)
    if n > 1 << 20:
        raise ValueError("trial solver accepts at most one MiB")
    if policy == 3:
        cut = forced_start(data)
        parts = (data[:cut], data[cut:])
        a, b = [optimize(lib, d, t, w, 0, 0) for d in parts]
        return a[0] + b[0] - 2, a[1] + b[1], a[2] + b[2]
    choices = ct.create_string_buffer(n)
    result = lib.price(
        data, n, w, access, policy, t.pred, t.step, t.size, t.orientations, choices
    )
    padded, bits = divmod(result, 2**32)
    assert padded % 8 == 0 and bits <= padded
    return group(n, access, policy) + padded // 8, bits, choices.raw


def trial_access(lib, t, msg, data, offsets):
    """Benchmark an already validated file. Never pass an unchecked body to C++."""
    if (
        len(msg) < 6
        or int.from_bytes(msg[:4]) != len(data)
        or any(not 0 <= i < len(data) for i in offsets)
    ):
        raise ValueError("bad lookup request")
    if msg[5] // 4 == 3:
        raise ValueError("forced restart is a sequential diagnostic")
    ptr = (ct.c_int * len(offsets))(*offsets)
    result = lib.lookup(msg, t.pred, t.step, t.orientations, ptr, len(offsets), data)
    if result == 2**64 - 1:
        raise AssertionError("access disagrees with source")
    return divmod(result, 2**32)


def write(data, t, w, access, policy, choices):
    """Emit the entire body. Return the bit ledger and actual update counts."""
    n = len(data)
    mark = forced_start(data) if policy == 3 else None
    cuts = boundaries(n, access, mark)
    header = bytearray(n.to_bytes(4))
    header.extend(
        (
            64 + 4 * MODELS.index(t.model) + WIDTHS.index(w),
            ACCESS.index(access) + 4 * policy,
        )
    )
    if mark is not None:
        header.extend(mark.to_bytes(4))
    body = bytearray()
    tag = literal = names = gamma = paid = tails = padding = updates = last = rank = 0
    s = 0
    for start, stop in pairwise(cuts):
        if policy:
            s = 0
        if start and access:
            header.extend(len(body).to_bytes(4))
            if not policy:
                header.append(s)
        end = stop - (stop - start) % w if w else stop
        acc = count = 0
        pos = start
        first_update = updates
        while pos < end:
            code = choices[pos]
            widthID, record = divmod(code, 40)
            r = 1 << widthID
            j, o = divmod(record, 4)
            assert (not w or w == r) and pos + r <= end
            x = int.from_bytes(data[pos : pos + r])
            if not w:
                h = 1 + (widthID > 0)
                tag += h
                acc = (acc << h) + (widthID + int(widthID > 0))
                count += h
            if not j:
                literal += r * 8
                names += 1
                acc = (acc << (1 + r * 8)) + x
                count += 1 + r * 8
            else:
                q = t.pred[s]
                names += 2
                acc = (acc << 2) + (2 + (q != j))
                count += 2
                if q != j:
                    rank += 3
                    acc = (acc << 3) + (j - 1 - (j > q))
                    count += 3
                d = x - VALUES[j - 1]
                z = 2 * abs(d) - (d < 0) + 1
                h = 2 * z.bit_length() - 1
                gamma += h
                acc = (acc << h) + z
                count += h
                if t.orientations == 4:
                    paid += 2
                    acc = (acc << 2) + o
                    count += 2
                updates += 1
                s = t.advance(s, j, o)
                if policy == 2:
                    s = 0
            while count >= 8:
                count -= 8
                body.append(acc >> count)
                acc &= (1 << count) - 1
            pos += r
        if policy == 2:
            last = updates
        elif policy:
            last += int(updates > first_update)
        else:
            last = int(updates > 0)
        for x in data[end:stop]:
            acc = (acc << 8) + x
            body.append(acc >> count)
            acc &= (1 << count) - 1
            tails += 8
        if count:
            padding += 8 - count
            body.append(acc << (8 - count))
    carried = (len(cuts) - 2) if access and not policy else 0
    ledger = [
        48,
        8 * (len(header) - 6 - carried),
        8 * carried,
        tag,
        names,
        rank,
        literal,
        gamma,
        paid,
        tails,
        padding,
    ]
    assert len(header) == group(n, access, policy)
    assert sum(ledger) == 8 * (len(header) + len(body))
    return bytes(header + body), ledger, [updates, last]


def read(msg):
    """No original bytes, search witness or expected mode enter the decoder."""
    if len(msg) < 6 or not 64 <= msg[4] < 64 + 4 * len(MODELS):
        raise ValueError("invalid motion header")
    n = int.from_bytes(msg[:4])
    m, v = divmod(msg[4] - 64, 4)
    t, w = table(MODELS[m]), WIDTHS[v]
    policy, k = divmod(msg[5], 4)
    if k == 3 or policy > 3 or (policy == 1 and k == 0) or (policy == 3 and k):
        raise ValueError("reserved mode")
    access = ACCESS[k]
    pos = group(n, access, policy)
    if pos > len(msg):
        raise ValueError("truncated directory")
    mark = int.from_bytes(msg[6:10]) if policy == 3 else None
    cuts = boundaries(n, access, mark)
    at = pos
    direct = 6
    out = bytearray()
    s = 0
    acc = bits = 0

    def take(h):
        nonlocal bits, at, acc
        while bits < h:
            if at == len(msg):
                raise ValueError("truncated body")
            acc = (acc << 8) + msg[at]
            at += 1
            bits += 8
        bits -= h
        x = acc >> bits
        acc &= (1 << bits) - 1
        return x

    for start, stop in pairwise(cuts):
        if policy:
            s = 0
        if start and access:
            if int.from_bytes(msg[direct : direct + 4]) != at - pos:
                raise ValueError("wrong checkpoint offset")
            direct += 4
            if not policy:
                if msg[direct] != s:
                    raise ValueError("wrong checkpoint state")
                direct += 1
        end = stop - (stop - start) % w if w else stop
        while len(out) < end:
            r = w or (1 if take(1) == 0 else 2 << take(1))
            if len(out) + r > end:
                raise ValueError("block crosses boundary")
            if not take(1):
                x = take(8 * r)
            else:
                j = t.pred[s]
                if take(1):
                    rank = take(3) + 1
                    j = rank + (rank >= j)
                h = 0
                while not take(1):
                    h += 1
                    if h > 8 * r:
                        raise ValueError("invalid correction size")
                z = (1 << h) + take(h)
                x = VALUES[j - 1] + (z // 2 if z & 1 else -(z // 2))
                if not 0 <= x < 1 << (8 * r):
                    raise ValueError("integer outside block")
                o = take(2) if t.orientations == 4 else 0
                s = t.advance(s, j, o)
                if policy == 2:
                    s = 0
            out.extend(x.to_bytes(r))
        out.extend(take(8) for _ in range(stop - end))
        if acc:
            raise ValueError("nonzero padding")
        bits = 0
    if at != len(msg):
        raise ValueError("trailing bytes")
    if mark is not None and mark != forced_start(out):
        raise ValueError("restart does not precede first outlier")
    return bytes(out)
