"""Two noisy transverse tests on the physical urgent marker family."""

from collections import Counter

from ..fiftyfive.inspectionword import family
from ..fiftysix.markerdates import deadlines


def run():
    out = []
    for m in (3, 4, 5, 6, 7, 8, 11, 16, 24, 31):
        j = m // 2
        D = deadlines(family(m)[m:] + family(m)[:m], 100 * m, 1, 2 * m + 1)
        widths = []
        for i in range(2 * m):
            for bad in range(j + 5):
                t = 0

                def ask(y, bad=bad):
                    nonlocal t
                    t += 1
                    return bool(y) ^ (t == bad)

                low = ask(i < m)
                if low and ask(i == 0):
                    # Only the urgent low can explain both yes replies
                    # without using the lie. All alternatives are lows.
                    act = 0
                else:
                    # Opposite candidates are spent already. Identities
                    # on the honest side have one potential error left.
                    same = set(range(1, m)) if low else set(range(m, 2 * m))
                    gone = list(range(m, 2 * m)) if low else list(range(m))
                    mixed = ask(i in same or i in gone[:j])
                    opposite = False
                    for y in gone[:j] if mixed else gone[j:]:
                        if ask(i == y):
                            opposite = not mixed or ask(i == y)
                            break
                    final_low = low != opposite
                    act = (2 if not mixed or opposite else 0) if final_low else 1
                assert D[i][act] >= t
                assert act != 2 or 1 <= bad <= t
                if bad <= t:
                    widths.append((t, int(bad > 0)))
        assert max(t for t, x in widths) == j + 4
        # The second set can be encoded from the already determined
        # side and the integer m. Also charge a literal subset code.
        out.append([m, j + 4, sorted(Counter(widths).items()), 4 * m])
    return out
