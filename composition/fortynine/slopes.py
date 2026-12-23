"""One packed slope/intercept word, actual escape traffic and inclusive tests."""

from collections import Counter
from struct import pack, unpack_from

from ..fortythree import slopes


def run(times, inputs):
    logs = {}

    def codec(n, mode, lo, hi, r, h):
        c = logs.setdefault((n, mode), Counter())
        store = bytearray()
        overflow = bytearray()
        for a, b in lo + hi:
            assert a == int(a) and b == int(b)
            if -32767 <= a < 32768 and -32768 <= b < 32768:
                store.extend(pack("<hh", int(a), int(b)))
            else:
                store.extend(pack("<hH", -32768, len(overflow) // 8))
                overflow.extend(pack("<ii", int(a), int(b)))
        c["raw"] += 8 * (len(lo) + len(hi))
        c["packed"] += len(store) + len(overflow)
        c["extra"] += len(overflow) // 8
        live = True
        for j, t in enumerate(lo + hi):
            a, b = unpack_from("<hh", store, j * 4)
            c["reads"] += live
            if a == -32768:
                c["overflow"] += live
                a, b = unpack_from("<ii", overflow, (b & 65535) * 8)
            assert (a, b) == t
            live = live and (a * r + b < h if j < len(lo) else a * r + b <= -h)

    slopes.run(times, inputs, True, codec)
    return [[*k, dict(v)] for k, v in logs.items()]
