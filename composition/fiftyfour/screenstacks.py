"""Independent reuse distances on every filtered request stream."""

from collections import Counter
from subprocess import check_output

from ..fiftythree._frames import FRAMES, addresses, hot, physical
from ..fortyseven.common import get
from ._prioritysets import build
from .chartfresh import address
from .chartlearn import mix, signature

CAPS = (96, 283, 2331)


def traffic(orders):
    expected = orders["normalizedMasks"]
    for lane in range(3):
        data = {}
        stream = []
        total = Counter()
        for z, variant in addresses(lane):
            X = mix(physical(z, variant))
            u = address(X)
            if u not in data:
                m = signature(X)
                data[u] = (len(data), m, hot(X))
            i, m, h = data[u]
            t, neg = divmod(z // FRAMES, 2)
            assert m == (expected[t] if neg else 127) and h == hot(X)
            total[m] += 1
            stream.append(f"{i} {m} {int(h)}")
        yield lane, len(data), total, stream


def run(times, inputs):
    result = []
    with build("screenstacks") as exe:
        for l, size, total, stream in traffic(get("chartlearn", inputs)):
            raw = "\n".join([str(len(stream)), *stream]) + "\n"
            lines = iter(check_output([exe], input=raw.encode()).splitlines())
            hist = []
            before = []
            for w in range(127):
                count = sum(c for u, c in total.items() if w & u == w)
                for j in range(6):
                    H, g, b, hot, *data = map(int, next(lines).split())
                    if not w:
                        before.append(H)
                    assert H == before[j] + g - b and H + sum(data[1::2]) == count
                    hist.append([H, g, b, hot, *data])
            assert next(lines, None) is None
            result.append(
                {"lane": l, "keys": size, "total": sorted(total.items()), "rows": hist}
            )
    assert result[1]["keys"] == result[2]["keys"] == 95312
    assert result[1]["total"] == result[2]["total"]
    return {"capacities": CAPS, "lanes": result}
