"""One late optional reversal followed by four protected comparisons."""

from functools import cache

from ..fiftyseven.movement import read
from ._write import emit


@cache
def post(clean, spent, t, robust):
    U = clean | spent
    if not U or U.bit_count() == 1:
        return 0
    if not t or U.bit_count() + t * clean.bit_count() > 1 << t:
        return -1
    n = U.bit_length()
    if U != (1 << n) - 1:
        pos = [j for j in range(n) if U >> j & 1]
        mask = sum((clean >> j & 1) << i for i, j in enumerate(pos))
        label = post(mask, ((1 << len(pos)) - 1) ^ mask, t, robust)
        return pos[label - 1] + 1 if label > 0 else label
    if robust:
        # State entries are (threshold index, permitted upper, clean or spent).
        # A query may leave a contiguous interval of permitted exact actions.
        R = []
        for i in range(n):
            for flag, mask in enumerate([spent, clean]):
                nxt = mask >> i
                if nxt:
                    R.append((i, i + (nxt & -nxt).bit_length() - 1, flag))
        return lift(tuple(R), t)
    for k in range(1, n):
        l = (1 << k) - 1
        if all(
            post(clean & a, (spent & a) | (clean & ~a), t - 1, False) >= 0
            for a in (l, ~l)
        ):
            return k
    return -1


@cache
def lift(R, t):
    if not R or max(i for i, j, c in R) <= min(j for i, j, c in R):
        return 0
    if not t:
        return -1
    for k in sorted({i for i, j, c in R})[1:]:

        def branch(low, k=k):
            return tuple(
                (i, j, c - int((i < k) != low)) for i, j, c in R if c or (i < k) == low
            )

        if all(lift(branch(low), t - 1) >= 0 for low in (True, False)):
            return k
    return -1


def solve(n, early, robust):
    full = (1 << n) - 1

    @cache
    def reflect(mask):
        return int(f"{mask:0{n}b}"[::-1], 2) | mask

    @cache
    def game(c, s, t):
        clean = reflect(c)
        all_ = reflect(c | s)
        if all_.bit_count() + (t + 4) * clean.bit_count() > 1 << (t + 4):
            return -1
        if not t:
            return post(clean, all_ ^ clean, 4, robust)
        for k in sorted(range(n + 1), key=lambda j: abs(n - 2 * j)):
            l = (1 << k) - 1
            if all(game(c & a, s & a | c & ~a, t - 1) >= 0 for a in (l, ~l)):
                return k
        return -1

    records = []

    def visit(c, s, t):
        k = game(c, s, t)
        if k < 0:
            return False
        if not c | s:
            return True
        records.append([c, s, t, k])
        if t:
            l = (1 << k) - 1
            for a in (l, ~l):
                assert visit(c & a, s & a | c & ~a, t - 1)
        return True

    return [visit(full, 0, early), records, game.cache_info().currsize]


def run():
    data = []
    for robust in [False, True]:
        n = 1
        for t in range(4, 10):
            while True:
                ok, steps, visits = solve(n, t - 4, robust)
                if not ok:
                    break
                last = steps
                n += 1
            n -= 1
            print(robust, t, n, visits, flush=True)
            data.append([robust, t, n, visits, last])
    return {"data": data, "enclosure": read("movement_turn", 65)["geometry"]}


if __name__ == "__main__":
    emit(run)
