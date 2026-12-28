"""When ordinary and mixed Boolean questions beat every parity tree."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache, reduce
from math import ceil
from operator import xor

from ..fiftyfive.booleans import cap
from ..fiftyfour.pathprices import tariff


def ball(n, v):
    return {v} | {v ^ (1 << i) for i in range(n)}


def send(x, read, n):
    return sum(read((x >> i) & 1) << i for i in range(n))


def five(x, read):
    """Call read(bit, True) for a protected response."""
    large = ((0, 7), (25, 30))
    small = ((26, 29), (3, 4))
    alpha = ball(5, 0) | ball(5, 7) | {10, 13, 18, 21}
    b = read(x not in alpha)
    i, j = large[b]
    if read(x in ball(5, i) | ball(5, j), True):
        return large[b][read(x in ball(5, j), True)], 1
    # The reserved location of a spent input outside the two small balls
    # determines which four-exception route it takes.
    spent = alpha if b else set(range(32)) - alpha
    other = set(range(32)) - spent - ball(5, i) - ball(5, j)
    u, v = (ball(5, c) for c in small[b])
    assert len(other) == 4 and other <= u | v and not u & v and (u | v) - other <= spent
    rest = sorted(spent - u - v)
    route = [set(rest[:4]), set(rest[4:])]
    a = read(x in v | route[1])
    if read(x in (u, v)[a]):
        return small[b][a], 1
    # Includes the two inputs whose first routing bit was corrupted and
    # those with the second bit corrupted.
    case = sorted(other | route[a])
    return case[send(case.index(x), read, 3)], 0


def six_blocks():
    centres = [
        j
        for j in range(64)
        if reduce(xor, (k + 1 for k in range(6) if j >> k & 1), 0) == 0
    ]
    spares = sorted(set(range(64)) - set.union(*(ball(6, c) for c in centres)))
    assert len(centres) == len(spares) == 8
    return centres, spares


def assign(x):
    centres, spares = six_blocks()
    slot = next(j for j in range(8) if x in ball(6, centres[j]) | {spares[j]})
    return centres, spares, slot


def ordinary(x, read):
    centres, spares, slot = assign(x)
    b = send(slot, read, 3)
    B = ball(6, centres[b])
    spent = sorted(
        set.union(*(ball(6, centres[b ^ d]) | {spares[b ^ d]} for d in [1, 2, 4]))
    )
    # Isolate a single clean word from a full ball.
    if read(x in B or x in spent[:8]):
        if read(x in B):
            return centres[b], 1
        tail = sorted(B | set(spent[:8]) | {spares[b]})
        return tail[send(tail.index(x), read, 4)], 0
    # One clean word and 23 spent. Reserve the all-zero word and its
    # five neighbors for the clean word.
    singleton = spares[b]
    tail = sorted(B | set(spent[8:]))
    labels = [j for j in range(32) if j.bit_count() > 1]
    y = send(0 if x == singleton else labels[tail.index(x)], read, 5)
    return (singleton if y.bit_count() <= 1 else tail[labels.index(y)]), 0


def mixed(x, read):
    centres, spares, slot = assign(x)
    b = read(slot >= 4)
    if read((slot // 4 == b) and (x not in spares), True):
        t = sum(read(slot >> j & 1, True) << j for j in range(2))
        return centres[4 * b + t], 1
    # Four clean words and all 32 words of the opposite half.
    pool = sorted(
        set.union(
            *(
                ball(6, centres[j]) | {spares[j]}
                for j in range(4 * (1 - b), 4 * (2 - b))
            )
        )
    )
    codes = (0, 7, 25, 30)
    labels = sorted(set(range(64)) - set.union(*(ball(6, c) for c in codes)))
    y = send(codes[slot % 4] if slot // 4 == b else labels[pool.index(x)], read, 6)
    for k, c in enumerate(codes):
        if y in ball(6, c):
            return spares[4 * b + k], 0
    return pool[labels.index(y)], 0


def audit(n, policy):
    questions = {}
    terminal = {}
    bills = Counter()

    def trial(x, where=-1, flag=False):
        path = ()
        i = j = 0

        def read(bit, protected=False):
            nonlocal i, j, path
            bit = int(bit)
            kind, d = questions.setdefault(path, (protected, {}))
            assert kind == protected and d.setdefault(x, bit) == bit
            y = bit
            if protected:
                i += 1
            else:
                if j == where:
                    y = 0 if flag else bit ^ 1
                j += 1
            path += (y,)
            return y

        answer = policy(x, read)
        assert terminal.setdefault(path, answer) == answer
        guess, d = answer
        assert (guess ^ x).bit_count() <= d
        bills[i, j, d] += 1
        return j

    for x in range(1 << n):
        nread = trial(x)
        for t in range(nread):
            trial(x, t)
            trial(x, t, True)
    assert not questions.keys() & terminal.keys()
    return [len(questions), len(terminal), [[*k, v] for k, v in sorted(bills.items())]]


def capacity(matrix, protected):
    @cache
    def best(i, j):
        if i >= len(matrix) or j >= len(matrix[i]) or not matrix[i][j]:
            return []
        r = matrix[i][j]
        answer = list(range(r, -1, -1))
        for cost in (1, 0) if protected else (1,):
            nextrow = best(i + 1 - cost, j + cost)
            for x, u in enumerate(nextrow):
                for y, v in enumerate(nextrow):
                    if u < cost * y or v < cost * x:
                        continue
                    k = x + y
                    answer.extend([-1] * (k + 1 - len(answer)))
                    answer[k] = max(answer[k], u + v - cost * k)
        return answer

    row = best(0, 0)
    best.cache_clear()
    return row


def table(n, limits, protect=True):
    # A strict challenge must have i*p+j*u+d*a below the target.
    M = []
    for i in range(n if protect else 1):
        col = []
        for j in range(n + 5):
            d = ceil(max((V - i * p - j * u) / a for V, p, u, a in limits)) - 1
            col.append(0 if d < 0 else cap(n, d))
        M.append(col)
    return M


def run(times, inputs):
    result = {
        name: audit(n, policy)
        for n, name, policy in [
            (5, "five", five),
            (6, "mixed", mixed),
            (6, "ordinary", ordinary),
        ]
    }
    checks = {}

    def test(name, M, protect=True):
        row = capacity(M, protect)
        checks[name] = [M, row, len(row) - 1]

    test("five", table(5, [(Q(39, 16), Q(1, 2), Q(5, 16), Q(1, 2))]))
    test("five_low", [[16, 16, 10, 10, 6, 2, 2, 1]], False)
    test("five_high", [[16, 16, 10, 6, 2, 2, 1, 1, 1]], False)
    for lo, hi, bill in [
        (Q(1, 5), Q(1, 4), lambda u: 5 * u + 1),
        (Q(1, 4), Q(5, 16), lambda u: 9 * u),
        (Q(5, 16), Q(1, 3), lambda u: u + Q(5, 2)),
    ]:
        test(f"six_{lo}", table(6, [(bill(u), Q(1, 2), u, Q(1, 2)) for u in [lo, hi]]))
    test("six_ordinary", table(6, [(Q(3), Q(1, 2), Q(1, 3), Q(1, 2))], False), False)
    result["caps"] = checks
    result["centres"] = six_blocks()
    fees = []
    for j in range(1, 121):
        u = Q(j, 240)
        parity = tariff(6, 12 * u, 6, 6, 0)[0] / Q(12)
        strict = max(5 * u + 1, 9 * u) < parity
        assert strict == (Q(1, 5) < u < Q(3, 10))
        if j in [48, 60, 72, 75, 80, 90]:
            fees.append([str(u), str(parity)])
    result["parity"] = fees
    return result
