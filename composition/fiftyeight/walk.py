"""Two disclosure dates on the physical Niven walk, including unknown damage."""

from functools import cache
from itertools import combinations

from ..fiftyseven.nivenwalk import GOALS, ROWS, result, step

NAMES = ".ABC...D"


def targets(h):
    s = h // 2
    r = h - s
    return ((r, r, s, 0), (0, 0, h, h), (r, r, s, h))


def make(h, w):
    s = h // 2
    r = h - s
    T = 6 * h - 3
    U = [t for t in range(1, T + 1, 2) if t % 3]
    Q = [t for t in range(1, T + 1, 2) if not t % 3]
    first = U[w] - 1
    second = min(4 * h - 2, 6 * (2 * s - w) - 4)
    point = dict.fromkeys(Q[:s], 3)
    point.update(dict.fromkeys(U[w : w + r], 1))
    point.update(dict.fromkeys(U[w + r : w + 2 * r], 2))
    both = dict(point)
    left = [i for i in range(second + 1, T + 1) if i % 2 and i not in point]
    assert len(left) >= h
    both.update(dict.fromkeys(left[:h], 7))
    act = dict.fromkeys(Q, 3)
    act.update(dict.fromkeys(U[w : w + h], 7))
    words = [tuple(a.get(t, 0) for t in range(1, T + 1)) for a in [point, act, both]]
    assert len({z[:first] for z in words}) == 1
    assert words[0][:second] == words[2][:second]
    return first, second, words


def extend(words, h):
    # Next six dates have odd positions U,U,Q.
    p = (0, 1, 0, 2, 0, 0) if h % 2 == 0 else (0, 0, 0, 0, 0, 3)
    a = (0, 7, 0, 0, 0, 3)
    b = (0, 1, 0, 2, 0, 7) if h % 2 == 0 else a
    return [word + tail for word, tail in zip(words, (p, a, b), strict=True)]


@cache
def price(t, e):
    return {r: v for r, v, _ in step(t + 1, e)}


def verify(words, h):
    bills = []
    for target, g, word in zip(targets(h), GOALS.values(), words, strict=True):
        assert len(word) == 6 * h - 3 and tuple(word.count(k) for k in ROWS) == target
        assert result(target, g, h - 1)
        costs = []
        for e in (0, 1, 4, 9):
            bill = sum(price(t % 24, e)[r] for t, r in enumerate(word))
            a, b, c = (2, 3, 4) if not e else (e + 3, e + 3, e + 4)
            assert bill == sum(i * j for i, j in zip(target, (a, b, c, c), strict=True))
            costs.append(bill)
        bills.append(costs)
    return bills


def inventory(h):
    # Independent backward reachability on exact, unpriced optimal row quotas.
    # A and B on U, C on Q and D on either. Remove service to
    # a third client only after the actual common prefix has been made.
    t = 6 * h - 3

    def choices(j):
        return [0] if j % 2 == 0 else ([0, 1, 2, 7] if j % 3 else [0, 3, 7])

    def add(x, r, sign):
        return tuple(v + sign * (r == q) for q, v in zip(ROWS, x, strict=True))

    back = []
    for target in targets(h):
        layers = [set() for _ in range(t + 1)]
        layers[t].add(target)
        for j in range(t, 0, -1):
            layers[j - 1] = {
                add(x, r, -1)
                for x in layers[j]
                for r in choices(j)
                if not r or x[ROWS.index(r)]
            }
        back.append(layers)
    common = {(0, 0, 0, 0)}
    answers = []
    for i in range(t + 1):
        if i:
            common = {add(x, r, 1) for x in common for r in choices(i)}
        common.intersection_update(*(b[i] for b in back))
        if not common:
            break
        reached = []
        for a, b in combinations(back, 2):
            now = common
            for j in range(i + 1, t + 1):
                after = {add(x, r, 1) for x in now for r in choices(j)}
                now = after & a[j] & b[j]
                if not now:
                    reached.append(j - 1)
                    break
        answers.append(max(reached))
    return answers


def run(times, inputs):
    result_table = []
    for h in range(2, 33):
        tests = []
        for w in range(h // 2):
            p, q, words = make(h, w)
            bills = verify(words, h)
            if h <= 7 or h == 32 and w in (0, 15):
                record = ["".join(NAMES[r] for r in word) for word in words]
            else:
                record = []
            tests.append([p, q, record])
            for new in range(h + 1, h + 5):
                words = extend(words, new - 1)
                verify(words, new)
        if h <= 8:
            expansion = [
                next(q for p, q, _ in tests if p >= i) for i in range(tests[-1][0] + 1)
            ]
            assert expansion == inventory(h)
        result_table.append([h, bills, tests])
    return result_table
