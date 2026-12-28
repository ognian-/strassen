"""Minimax display choices with one common credit, expiry and prefix stops."""

from functools import cache
from itertools import product

from ..fiftyfive import quotecredit
from ..fortyseven.common import past
from .menuclock import CALLS, CHANGES, alternatives, offer

MODES = ("defer", "early", "late", "joint", "immediate", "pending")
CREDITS = (300, 600, 900, 3000)
QUOTES = tuple(range(3))
ACTIONS = tuple(range(3))
PENDING = 35
REFRESH = 100
REVISION = 70
ENABLE = 40


def loss(n, fee, a, slope=50):
    v = [0, *[slope * n - 1 - p for p in fee]]
    return max(v) - v[a]


@cache
def worst(i, j, a):
    # A missing answer leaves every posting possible. We count the two
    # endpoints even if the maximizing service is indifferent between them.
    V = [
        loss(CALLS[i], m, a, s)
        for k, m in enumerate(alternatives(i))
        if j in (k, None)
        for s in (45, 55)
    ]
    return max(V), V.count(max(V))


def high(options):
    cost = max(v for v, n in options)
    return cost, sum(n for v, n in options if v == cost)


def low(options):
    # First minimizing command in fixed order. Only adversity is counted.
    return min(options, key=lambda entry: entry[0][0])


def plus(pair, c):
    return pair[0] + c, pair[1]


def game(mode, h, stop=None):
    """Minimum worst premium. Without stop charge just the last horizon."""
    assert mode in MODES
    masks = (0,) if mode in ("late", "defer") else range(4)
    can_revise = mode not in ("early", "defer")
    can_pending = mode not in ("immediate", "defer")
    can_refresh = mode not in ("pending", "defer")

    @cache
    def V(i, b, k):
        if i == h:
            return ((-stop[i] if stop else 0, 1), None)
        options = []
        for mask, pending in product(masks, range(1 + int(can_pending and i > 0))):
            start = ENABLE * mask.bit_count() + PENDING * pending
            if b < start:
                continue
            flags = range(1 + int(i > 0 and k > 0))
            branches = []
            choices = []
            for flag in flags:
                (v, n), record = second(
                    i, b - start, k - flag, mask, bool(pending and not flag)
                )
                branches.append((v + start, n))
                choices.append(record)
            if stop and i:
                # Activation is paid during the preceding job only if a
                # pending observation has to follow it then.
                branches.append(((start if pending else 0) - stop[i], 1))
            options.append((high(branches), (mask, pending, tuple(choices))))
        return low(options)

    @cache
    def second(i, b, k, mask, known):
        options = []
        for ask in range(1 + int(can_refresh and not known and b >= REFRESH)):
            records = []
            branches = []
            for j in QUOTES if known or ask else (None,):
                actions = []
                for a in ACTIONS:
                    extra = REVISION if a and not (mask & a) else 0
                    if extra and not can_revise:
                        continue
                    left = b - ask * REFRESH - extra
                    if left < 0:
                        continue
                    (tail, ties), _ = V(i + 1, left, k)
                    w, count = worst(i, j, a)
                    actions.append(((tail + w + extra, ties * count), a))
                value, pick = low(actions)
                records.append(pick)
                branches.append(value)
            options.append((plus(high(branches), ask * REFRESH), (ask, tuple(records))))
        return low(options)

    def state(budget, k=2):
        return V(0, budget, k)[0]

    def play(budget):
        log = []
        k = 2
        for i in range(h):
            mask, pending, C = V(i, budget, k)[1]
            changed = int(i in CHANGES)
            k -= changed
            ask, A = C[changed]
            fee = offer(i)
            j = alternatives(i).index(fee)
            a = A[j] if len(A) == 3 else A[0]
            revise = int(bool(a and not (mask & a)))
            paid = (
                mask.bit_count() * ENABLE
                + pending * PENDING
                + ask * REFRESH
                + revise * REVISION
            )
            budget -= paid
            assert budget >= 0
            log.append(
                [
                    mask,
                    pending,
                    ask,
                    revise,
                    a,
                    paid,
                    loss(CALLS[i], fee, a) + paid,
                    budget,
                ]
            )
        return log

    def clear():
        V.cache_clear()
        second.cache_clear()

    return state, play, clear


def run(times, inputs):
    hist = quotecredit.run({}, inputs)
    assert hist == past(55, "quotecredit") and hist["budget"][3]["arbitrary"][0] == 5201
    assert len({q for i in range(len(CALLS)) for q in alternatives(i)}) == 27
    allrows = {}
    for mode in MODES:
        cum = {b: [0] for b in CREDITS}
        final = {}
        for h in range(1, len(CALLS) + 1):
            value, play, clear = game(mode, h)
            for b in CREDITS:
                v, n = value(b)
                cum[b].append(v)
                if h == len(CALLS):
                    final[b] = [v, n, play(b)]
            clear()
        rows = []
        for b in CREDITS:
            value, play, clear = game(mode, len(CALLS), tuple(cum[b]))
            excess, number = value(b)
            replay = play(b)
            clear()
            rows.append([b, cum[b], *final[b], excess, number, replay])
        allrows[mode] = rows
    return {"modes": allrows, "previous": hist["budget"][3]["arbitrary"]}
