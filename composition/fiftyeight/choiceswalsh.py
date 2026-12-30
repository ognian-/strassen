"""Two different damage menus on one physical list, with and without resets."""

from fractions import Fraction as Q
from itertools import product

from ..fiftyfive.stalerows import groups, roots
from ..fiftyseven.choicesbase import normalized, past
from ..fiftyseven.choiceslists import Prices, durable


def slopes(D, first):
    # For every budget compare first truthful or reset depth plus
    # second robust depth under one arbitrary new fault.
    a = first[0]
    lines = []
    for n, r, z in sorted(D):
        if lines and r >= lines[-1][1]:
            continue
        while len(lines) > 1:
            i, c, _ = lines[-1]
            j, d, _ = lines[-2]
            if (c - r) * (i - j) < (d - c) * (n - i):
                break
            lines.pop()
        lines.append((n, r, z))
    for n, r, z in lines:
        assert n == sum(z)
    assert a == 0
    return [
        [
            n,
            r,
            z,
            None if not i else str(Q(lines[i - 1][1] - r, 2 * (n - lines[i - 1][0]))),
        ]
        for i, (n, r, z) in enumerate(lines)
    ]


def robust_counts():
    P = Prices()
    first = past(57, "choiceslists")
    tests = [
        (unit, x, u, -1, 0, d)
        for unit in (True, False)
        for (x, u), d in P.previous(unit).items()
    ]
    order, _ = P.batch(tests)
    truth = {tests[j][:3]: v for j, v in zip(order, first["truth"], strict=True)}
    fronts = []
    for unit, exposed, axis, reset in product(
        (False, True), (False, True), range(4), (False, True)
    ):
        L = P.previous(unit)
        options = []
        for counts in product(range(4 if exposed else 2), repeat=4):
            keep = tuple(c if j == axis else 0 for j, c in enumerate(counts))
            one = roots(1 << axis, keep, exposed)
            two = roots(15, counts, exposed)
            v = max(L[z] if reset else truth[unit, *z] for z in one)
            w = max(L[z] for z in two)
            options.append([sum(counts), v + w, counts])
        table = slopes(options, min(options))
        fronts.append([unit, exposed, axis, reset, table])
    return fronts


def audit():
    D = past(54, "hubreads")
    T = D["exact"][1][1]
    truths = []
    noisy = []
    for w, q, m in D["masks"]:
        for err in range(12):
            i = j = 0
            while T[j][0] >= 0:
                k, l, r = T[j]
                i += 1
                j = r if ((w >> k) & 1) ^ (i == err) else l
            assert T[j][1] == q
            if err == 0:
                truths.append(i)
            elif err <= truths[-1]:
                noisy.append(i)
    assert max(truths) == 10 and max(noisy) == 11
    # Every certified double is the true OR. On a discrepancy all raw
    # questions are now honest, recover its two source bits.
    words = D["masks"]
    recover = []
    for j in range(4):
        for w, q, m in words:
            g = groups(w)
            p = (g & ~(1 << j)) | (int(bool(w >> (4 + 2 * j) & 3)) << j)
            assert p == g
        recover.append(len(words))
    return {
        "honest": max(truths),
        "false": [len(noisy), max(noisy)],
        "repair": recover,
        "before": durable(),
    }


def run(times=None, inputs=None):
    records = robust_counts()
    for unit, exp, axis, reset, row in records:
        prices = [z[:2] for z in row]
        expected = (
            [[0, 7], [4 if exp else 2, 5]]
            if unit
            else [[0, 19], [3, 13], [8, 9]]
            if exp
            else [[0, 19], [1, 15], [4, 9]]
        )
        assert prices == [[n, d + int(reset)] for n, d in expected], (
            unit,
            exp,
            axis,
            reset,
            row,
        )
    return normalized({"lists": records, "control": audit()})
