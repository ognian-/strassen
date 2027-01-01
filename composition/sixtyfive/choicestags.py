"""Two error channels on one disclosed date class."""

from functools import cache
from itertools import product

from ..sixtyfour.choicestriple import gaps
from ._write import emit


@cache
def pairs(n):
    def one(j):
        return (-j, j, 0) if j == 2 else (-j, j)

    return [(x, y) for t in range(1, n) for x, y in product(one(t), one(n - t))]


def value(e, c, i):
    a, b = c[i] * e[i], sum(x * y for x, y in zip(e, c))
    return max(abs(b), abs(a) + abs(b - a) - 2)


def solve(diffs, k, early):
    log = []
    for n in range(2 * k + int(early), 3 * k + 6):
        trials = 0
        for L in range(k + int(early), n - k + 1):
            for x, y in pairs(L):
                if x < 0 or (early and x < k):
                    continue
                if not early and abs(x) + abs(y) < k:
                    continue
                for a, b in pairs(n - L):
                    if abs(a) + abs(b) < k:
                        continue
                    c = (x, y, a, b)
                    for i in range(4):
                        trials += 1
                        if all(value(e, c, i) >= k for e in diffs):
                            return n, c, i, log
        log.append(trials)
    raise AssertionError


def run():
    output = []
    for mode in ("price", "audit"):
        D = gaps(mode)
        answers = []
        for k in (3, 4, 5, 6, 7, 9):
            answers.append([k, solve(D, k, False), solve(D, k, True)])
        print(mode, [(k, u[:3], v[:3]) for k, u, v in answers], flush=True)
        output.append([mode, D, answers])
    return output


if __name__ == "__main__":
    emit(run)
