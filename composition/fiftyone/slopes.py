"""Dense signed pairs. One escape per overflow, cache traffic on the actual prefix."""

from collections import OrderedDict, defaultdict
from time import perf_counter

from ..fortythree import slopes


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
        for w in [10, 11, 12]:
            d = 1 << (w - 1)
            M = 2 * d - 1
            words = bytearray()
            overflow = []
            reads = []
            for i, (a, b, r) in enumerate(L):
                if not (-d < a < d and -d <= b < d):
                    assert w >= 8
                    overflow.append((a, b))
                    a, b = -d, (len(overflow) - 1) & M
                v = (a & M) | ((b & M) << w)
                p = i * w * 2
                j = p // 8
                if p % 8:
                    words[j] |= (v << (p % 8)) & 255
                words.extend(
                    (v >> (8 - p % 8 if p % 8 else 0)).to_bytes(
                        (2 * w - (8 - p % 8 if p % 8 else 0) + 7) // 8, "little"
                    )
                )
                reads.append((j, p % 8, r))
            # Banked escapes use an external high-part index per 128 records.
            block = []
            escapes = misses = 0
            bank = OrderedDict()
            start = perf_counter()
            for i, ((a, b, _), (j, r, live)) in enumerate(zip(L, reads)):
                if not i % 128:
                    block.append(escapes)
                count = (r + 2 * w + 7) // 8
                v = int.from_bytes(words[j : j + count], "little") >> r
                x, y = ((q & M) ^ d for q in (v, v >> w))
                x -= d
                y -= d
                hits = [j, j + count - 1]
                if x == -d:
                    offset = block[-1] + ((y - block[-1]) & M)
                    assert offset == escapes
                    x, y = overflow[offset]
                    escapes += 1
                    hits.extend(
                        [
                            len(words) + 8 * offset,
                            len(words) + 8 * offset + 7,
                            len(words) + 8 * len(overflow) + 4 * (i // 128),
                        ]
                    )
                assert (a, b) == (x, y)
                if live:
                    for q in hits:
                        line = q // 64
                        if line not in bank:
                            misses += 1
                        bank[line] = True
                        bank.move_to_end(line)
                        if len(bank) > 64:
                            bank.popitem(last=False)
            rows.append(
                [
                    *key,
                    w,
                    len(L),
                    len(words) + 8 * escapes + (4 * len(block) if escapes else 0),
                    escapes,
                    misses,
                    perf_counter() - start,
                ]
            )
    return rows
