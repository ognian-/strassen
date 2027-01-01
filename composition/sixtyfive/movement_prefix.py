"""Public prefix before a contingent request for the entire leaf."""

from ..sixtythree import movement_reuse as smooth
from ._write import emit


def run():
    sensors, leaves = smooth.geometry()
    full = sum(leaves)

    def pure(s):
        return not any(s & x and s & ~x for x in leaves)

    def one_more(T):
        # A compulsory 41 followed by 16 or 34 would cost at most 2n.
        n = T.bit_count()
        cap = 2 * n
        best = [cap, 41, [16, 34]]
        scores = []
        if pure(T):
            return [n, [0, None, []], 0, []]
        for j, M in enumerate(sensors, 1):
            P, N = T & M, T & ~M
            sides = [z for z in (P, N) if not pure(z)]
            lower = n + sum(z.bit_count() for z in sides)
            if lower >= cap:
                continue
            val = n
            chosen = []
            for S in sides:
                left, ix = min(
                    (sum(s.bit_count() for s in (S & x, S & ~x) if not pure(s)), i)
                    for i, x in enumerate(sensors, 1)
                )
                val += S.bit_count() + left
                last = []
                for x in S & sensors[ix - 1], S & ~sensors[ix - 1]:
                    if not pure(x):
                        last.append(
                            next(
                                (
                                    i
                                    for i, y in enumerate(sensors, 1)
                                    if pure(x & y) and pure(x & ~y)
                                ),
                                0,
                            )
                        )
                chosen.append([ix, last])
            scores.append([val, j, chosen])
            if not any(0 in tail for a, tail in chosen) and val < best[0]:
                best = scores[-1]
        lower = min([cap] + [s[0] for s in scores])
        return [n, best, lower, sorted(scores)[:3]]

    data = []
    for i in [26, 16, 34, 41]:
        for bit, x in enumerate([full ^ sensors[i - 1], sensors[i - 1]]):
            q = one_more(x)
            data.append([i, bit, *q])
            print(data[-1], flush=True)
    return data


if __name__ == "__main__":
    emit(run)
