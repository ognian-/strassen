"""Four resident tables, four metadata slots, and bounded admission history."""

from collections import OrderedDict
from random import Random

from .common import past


def run(times, inputs):
    keys = past(44, "slopes")
    stream = [j for j in range(len(keys)) for _ in range(2 + j)]
    Random(45).shuffle(stream)

    def walk(L, limit):
        history = OrderedDict()
        cache = OrderedDict()
        bill = loads = drops = 0
        for j, i in enumerate(L):
            c, k = keys[i][-2:]
            count, last = history.pop(i, (0, -100000))
            bill += 1
            if i in cache:
                cache.move_to_end(i)
            elif count >= k and j - last <= limit:
                loads += 1
                if len(cache) == 4:
                    cache.popitem(last=False)
                cache[i] = 1
                bill += c["updates"] + c["turns"]
            if len(history) == 4:
                history.popitem(last=False)
                bill += 1
                drops += 1
            history[i] = (count + 1, j)
            bill += c["reads"] + c["tested"] if i in cache else c["raw"]
        return [bill, loads, drops]

    trial = [[k, walk(stream, k)] for k in (0, 1, 2, 3, 4, 6, 8, 16, 32, 64, 128)]
    h = min(trial, key=lambda x: x[1])[0]
    return dict(
        train=trial, limit=h, held=walk(stream[::-1], h), always=walk(stream[::-1], 128)
    )
