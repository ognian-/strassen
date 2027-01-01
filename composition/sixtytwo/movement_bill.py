"""Sell the singleton bit only on binding residual boards."""

from collections import Counter
from functools import cache

from ..fiftyseven.movement import read
from ..sixtyone.movement_tariff import arrange, bits, good, records
from ._write import emit


def run():
    data = read("movement_tariff", 61)
    choices = {
        (tuple(r), k, b): (i, m) for k, b, z, i, m, *r in data["policies"]["solo"]
    }
    assert len(choices) == 882 and len(data["post"]) == 654
    sizes = tuple(a for _, a, _ in data["archive"]["physical"])
    start = tuple(sorted(arrange(a, i == sizes.index(10)) for i, a in enumerate(sizes)))

    def separate(h, k, b, ans=None):
        board = tuple(
            sorted(
                (x >> 4, x & 7 if ans is None or bool(x & 8) == ans else 7) for x in h
            )
        )
        return good(board, k, b) is not None

    def cut(h, i, m):
        r = h[:i] + h[i + 1 :]
        n = tuple(sorted(r + ((h[i] - 16 * m - 1,) if h[i] >> 4 > m else ())))
        return r, n

    @cache
    def hot(h, k, b):
        if separate(h, k, b):
            return 0
        if not all(separate(h, k, b, a) for a in (True, False)):
            return 10**8
        cost = records(tuple(x >> 4 for x in h), k)
        for i, x in enumerate(h):
            for m in range(1, (x >> 4) + 1):
                if 1 + bits(m) > min(b, x & 7):
                    continue
                r, n = cut(h, i, m)
                cost = min(cost, m * hot(r, k - 1, b - 1 - bits(m)) + hot(n, k, b - 1))
        return cost

    @cache
    def go(h, k, b):
        total = records(tuple(x >> 4 for x in h), k)
        assert 0 <= b <= 29
        if not k or k == len(h):
            assert b >= sum(bits(x >> 4) for x in h) * int(k > 0)
            return Counter(
                {("rank", b - sum(bits(x >> 4) for x in h) * int(k > 0)): total}
            )
        if b <= 5:
            assert all(separate(h, k, b, a) for a in (True, False))
            cost = hot(h, k, b)
            if not cost:
                return Counter({("alone", b): total})
            log.add((h, k, b, total, cost))
            return Counter({("needed", b): total, ("sale", b): cost})
        i, m = (h.index(arrange(9)), 8) if b == 29 else choices[h, k, b]
        r, n = cut(h, i, m)
        return Counter(
            {a: m * v for a, v in go(r, k - 1, b - 1 - bits(m)).items()}
        ) + go(n, k, b - 1)

    log = set()
    counts = go(start, 6, 29)
    assert sum(v for (a, b), v in counts.items() if a != "sale") == 185464547
    return {
        "counts": [[a, b, v] for (a, b), v in sorted(counts.items())],
        "nodes": sorted(log),
        "old": data["leaves"],
        "tapes": [r[:5] for r in data["tapes"]],
        "policy": [len(choices), len(data["post"])],
    }


if __name__ == "__main__":
    emit(run)
