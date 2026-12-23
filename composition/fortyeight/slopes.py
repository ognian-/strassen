"""Byte partition for a slope cache and per-key admission records."""

from collections import OrderedDict
from random import Random

from .common import past


def run(times, inputs):
    keys = past(44, "slopes")

    def stream(seed):
        rows = [j for j in range(len(keys)) for _ in range(2 + j)]
        if seed:
            Random(seed).shuffle(rows)
        return rows

    def walk(L, budget, n, limit, compressed):
        history = OrderedDict()
        cache = OrderedDict()
        bill = loads = drops = 0
        for j, i in enumerate(L):
            c, k = keys[i][-2:]
            count, last = history.pop(i, (0, -100000))
            bill += 1
            size = 8 * c["retained"]
            packed = compressed and c["retained"] == max(
                t[-2]["retained"] for t in keys
            )
            if packed:
                size //= 2
            room = budget - 24 * n
            if i in cache:
                cache.move_to_end(i)
            elif size <= room and count >= k and j - last <= limit:
                loads += 1
                while sum(cache.values()) + size > room:
                    cache.popitem(last=False)
                cache[i] = size
                bill += c["updates"] + c["turns"]
            if n:
                if len(history) == n:
                    history.popitem(last=False)
                    bill += 1
                    drops += 1
                history[i] = (count + 1, j)
            bill += (1 + packed) * c["reads"] + c["tested"] if i in cache else c["raw"]
        return [bill, loads, drops]

    out = []
    for b in [131072, 262144, 8 * 58775 + 96, 524288, 1048576]:
        menu = [(n, t) for n in range(13) for t in (0, 1, 2, 4, 8, 16, 32, 64, 128)]

        for packed in (False, True):
            a, n, t = min([walk(stream(45), b, n, t, packed), n, t] for n, t in menu)
            out.append(
                [
                    b,
                    packed,
                    n,
                    t,
                    a,
                    walk(stream(0), b, n, t, packed),
                    walk(stream(0), b, 0, 0, False),
                ]
            )
    return out
