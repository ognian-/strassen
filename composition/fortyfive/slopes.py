"""Mixed LRU stream of historical hulls with observed-frequency admission."""

from collections import Counter, OrderedDict
from random import Random

from .common import get


def run(times, inputs):
    keys = get("slopes")
    stream = [j for j in range(len(keys)) for _ in range(2 + j)]
    other = stream.copy()
    Random(45).shuffle(other)

    def walk(L, cap, rule):
        count = Counter()
        cache = OrderedDict()
        bill = loads = evicted = hits = 0
        for i in L:
            *_, c, k = keys[i]
            if i in cache:
                hits += 1
                cache.move_to_end(i)
            elif cap and (rule == "eager" or count[i] >= k):
                if len(cache) == cap:
                    cache.popitem(last=False)
                    evicted += 1
                cache[i] = 1
                loads += 1
                bill += c["updates"] + c["turns"]
            count[i] += 1
            bill += c["reads"] + c["tested"] if i in cache else c["raw"]
        return [bill, loads, hits, evicted]

    return [
        [
            walk(L, 0, "none"),
            [
                [k, walk(L, k, "eager"), walk(L, k, "late")]
                for k in (1, 2, 4, 8, len(keys))
            ],
        ]
        for L in (stream, other)
    ]
