"""A common maximizing continuation for every posted Walsh list."""

from ..fortyseven.common import past
from ._write import emit


def run():
    data = []
    for unit, mode, j, V, *_ in past(61, "choicesrenew")["prices"]:
        if unit or mode == "end":
            continue
        others = [j ^ i for i in range(1, 4)]
        mate = others.index(j ^ 1)
        marked = []
        for z, g, T, _B, A in V:

            def half(indices, z=z, mode=mode):
                counts = [
                    (2 if mode == "verified" and z[i] else min(z[i], 2))
                    for i in indices
                ]
                if not counts or min(counts) == 2:
                    return 4, 5
                if min(counts) == 1:
                    return 6, 7 + int(counts.count(1) == 2)
                if counts.count(0) == 2:
                    return 10, 11
                return 8, 9

            def price(indices, half=half):
                return max(half([i for i in indices if i // 2 == k]) for k in (0, 1))

            assert price([j])[0] == g and price(range(4))[0] == T
            assert [list(price([j, i])) for i in others] == A
            excess = [i for i, (a, b) in enumerate(A) if b - a > 1]
            if excess:
                assert excess == [mate] and mode == "exposed"
                marked.append(z)
        profiles = []
        for h in (4, 5, 9, 16):
            p = 5 if mode == "exposed" else 10
            for forced in (False, True):
                strict = []
                wins = 0
                for a in range(h + 1):
                    for b in range(h - a + 1):
                        counts = (a, b, h - a - b)
                        ends = [
                            i
                            for i, t in enumerate(counts)
                            if t
                            and (
                                not forced
                                or max(
                                    2 * (s - int(i == k)) for k, s in enumerate(counts)
                                )
                                <= h
                                and 2 * t <= h + 1
                            )
                        ]
                        if not ends:
                            continue
                        worst = mate if mate in ends else ends[0]
                        bills = []
                        for z, g, T, _B, A in V:
                            base = (h + 2) * p * sum(z) + 8 * (
                                g + T + sum(x * s for (x, y), s in zip(A, counts))
                            )
                            row = [base + 8 * (A[i][1] - A[i][0]) for i in ends]
                            assert row[ends.index(worst)] == max(row)
                            bills.append(row)
                        best = [min(col) for col in zip(*bills)]
                        if min(best) != max(best):
                            strict.append([counts, ends, best])
                        wins += 1
                profiles.append([h, forced, wins, len(strict), strict[:2]])
        data.append([mode, j, mate, marked, profiles])
    return data


if __name__ == "__main__":
    emit(run)
