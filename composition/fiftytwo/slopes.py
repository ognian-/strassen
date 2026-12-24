"""Variable-width 128-pair units. Charge all 9-byte descriptors and escape offsets."""

from collections import Counter, OrderedDict, defaultdict
from struct import pack, unpack_from
from time import perf_counter

from ..fortythree import slopes


def trial(L, choices, back):
    words, extra, index = bytearray(), bytearray(), bytearray()
    stats = Counter()

    def cost(block, w):
        d = 1 << (w - 1)
        return (2 * len(block) * w + 7) // 8 + 8 * sum(
            not (-d < a < d and -d <= b < d) for a, b, _ in block
        )

    start = perf_counter()
    for j in range(0, len(L), 128):
        block = L[j : j + 128]
        w = min(choices, key=lambda w, block=block: (cost(block, w), -w))
        index += pack("<IIB", len(words), len(extra) // 8, w)
        stats[w] += 1
        d = 1 << (w - 1)
        mask = 2 * d - 1
        bits = 0
        for i, (a, b, _) in enumerate(block):
            if not (-d < a < d and -d <= b < d):
                a0, b0 = a, b
                a, b = -d, len(extra) // 8 & mask
                extra += pack("<ii", a0, b0)
            bits |= ((a & mask) | ((b & mask) << w)) << (2 * w * i)
        words += bits.to_bytes((2 * w * len(block) + 7) // 8, "little")
    construction = perf_counter() - start

    def read(i):
        base, esc, w = unpack_from("<IIB", index, i // 128 * 9)
        d = 1 << (w - 1)
        mask = 2 * d - 1
        pos, r = divmod(2 * w * (i % 128), 8)
        j = base + pos
        stop = j + (r + 2 * w + 7) // 8
        data = int.from_bytes(words[j:stop], "little") >> r
        a = ((data & mask) ^ d) - d
        b = (((data >> w) & mask) ^ d) - d
        q = None
        if a == -d:
            q = 8 * (esc + ((b - esc) & mask))
            a, b = unpack_from("<ii", extra, q)
        return a, b, j, stop, q

    ordered = range(len(L) - 1, -1, -1) if back else range(len(L))
    start = perf_counter()
    for i in ordered:
        a, b, *_ = read(i)
        assert (a, b) == L[i][:2]
    reconstruction = perf_counter() - start
    trace = []
    end = len(index) + len(words)
    for i in ordered:
        if L[i][-1]:
            _, _, j, stop, q = read(i)
            p = i // 128 * 9
            trace.extend([p, p + 8, len(index) + j, len(index) + stop - 1])
            if q is not None:
                trace.extend([end + q, end + q + 7])
    bank = OrderedDict()
    misses = 0
    start = perf_counter()
    for addr in trace:
        line = addr // 64
        if line not in bank:
            misses += 1
        bank[line] = True
        bank.move_to_end(line)
        if len(bank) > 64:
            bank.popitem(last=False)
    return [
        list(choices),
        back,
        sorted(stats.items()),
        len(index),
        len(extra) // 8,
        end + len(extra),
        misses,
        construction,
        reconstruction,
        perf_counter() - start,
    ]


def run(times, inputs):
    logs = defaultdict(list)

    def collect(n, mode, lo, hi, r, h):
        active = True
        for j, (a, b) in enumerate(lo + hi):
            assert (int(a), int(b)) == (a, b)
            logs[n, mode].append((int(a), int(b), active))
            active = active and (a * r + b < h if j < len(lo) else a * r + b <= -h)

    slopes.run(times, inputs, True, collect)
    rows = []
    for key, L in logs.items():
        compares = [(11,), (12,), range(8, 12), range(8, 13)]
        for back in (False, True):
            for choices in compares[:: (-1 if back else 1)]:
                rows.append([*key, len(L), *trial(L, choices, back)])
    return rows
