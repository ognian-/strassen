"""Sparse adjacent calendar with a known price profile."""

from collections import defaultdict
from itertools import permutations

from ._write import emit


def responses(r, layout):
    groups = defaultdict(list)
    for x in permutations(range(6), 4):
        if any(x[i] < 1 + i // 2 for i in range(r)):
            continue
        marks = set(x)
        hot = tuple(i for i in range(5) if layout >> i & 1 and ({i, i + 1} & marks))
        groups[x[:r], hot].append(x)
    tariffs = defaultdict(int)
    for (_, hot), xs in groups.items():
        seen = defaultdict(int)
        for k, x in enumerate(xs):
            for m in range(16):
                if (m + 1) % (1 << r) or any(not (m >> i & 3) for i in range(r, 3)):
                    continue
                message = tuple(a if m >> i & 1 else -1 for i, a in enumerate(x))
                if all(i in message or i + 1 in message for i in hot):
                    if not r and hot == (0, 2, 4):
                        # One of the two ways selects positive permutation sign.
                        if m.bit_count() != 3:
                            continue
                        order = sorted(range(4), key=message.__getitem__)
                        if (
                            sum(
                                u > v
                                for i, u in enumerate(order)
                                for v in order[i + 1 :]
                            )
                            % 2
                        ):
                            continue
                    seen[message] |= 1 << k
        need = (1 << len(xs)) - 1
        sets = sorted(set(seen.values()), reverse=True)
        while need:
            mask = max(sets, key=lambda s: (need & s).bit_count())
            assert need & mask
            tariffs[hot] += 1
            need &= ~mask
    return max(tariffs.values())


def run():
    data = []
    for r in range(5):
        row = [responses(r, l) for l in range(32)]
        print(r, max(row), [i for i, n in enumerate(row) if n == max(row)], flush=True)
        data.append(row)
    assert max(map(max, data)) == 120
    return data


if __name__ == "__main__":
    emit(run)
