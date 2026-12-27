"""Finite shortest paths for the delay and overwrite experiments."""

from functools import cache

from ..liv_pilot.bytebook import gamma
from ..liv_pilot.frames import START, VALUES, G, L, change

WIDTHS = {False: (1,), True: (1, 2, 4)}
TAGS = {1: "0", 2: "10", 4: "11"}
PERIOD = {
    L: (3, 5, 7, 11, 13, 17, 19, 23, 19, 17, 13, 11, 7, 5, 3, 2),
    G: (3, 2, 13, 2),
}
ENDS = {
    L: ((3, 9, 3, 2), (2, 3, 3, 2)),
    G: ((3, 9, 13, 2), (23, 2, 13, 2)),
}
HEAD_LABELS = {L: (2, 3, 4, 5), G: (2, 1, 6, 1)}
END_LABELS = {
    L: ((2, 3, 2, 1), (1, 2, 2, 1)),
    G: ((2, 1, 6, 1), (9, 1, 6, 1)),
}


def head(mode):
    return PERIOD[mode][:4] + (2,)


def block(mode, k, bit):
    return head(mode) + (255,) * k + ENDS[mode][bit]


def predictor_tail(mode, n):
    cycle = PERIOD[mode]
    q, r = divmod(n, len(cycle))
    return cycle * q + cycle[:r]


def route(mode, mixed, k, bit, guess=None):
    """Use the guessed trigger even if the ending turns out differently."""
    w = max(WIDTHS[mixed])
    assert k % w == 0
    j = 1 + (bit if guess is None else guess)
    return (
        [(1, x) for x in (*HEAD_LABELS[mode], j)]
        + [(w, 0)] * (k // w)
        + [(1, x) for x in END_LABELS[mode][bit]]
    )


@cache
def states(mode):
    group = {START}
    while True:
        old = len(group)
        group.update(change(mode, s, j) for s in tuple(group) for j in range(1, 10))
        if old == len(group):
            return tuple(sorted(group))


@cache
def word(q, mixed, piece, j):
    width = len(piece)
    tag = TAGS[width] if mixed else ""
    x = int.from_bytes(piece, "big")
    if not j:
        return tag + "0" + format(x, f"0{width * 8}b")
    prefix = "10" if j == q else "11" + format(j - 1 - int(j > q), "03b")
    return tag + prefix + gamma(x - VALUES[j - 1])


def emit(mode, mixed, data, choices, state=START):
    i = 0
    codes = []
    for w, j in choices:
        assert w in WIDTHS[mixed] and 0 <= j <= 9 and i + w <= len(data)
        codes.append(word(state[1], mixed, data[i : i + w], j))
        state = change(mode, state, j)
        i += w
    assert i == len(data)
    return "".join(codes), state


@cache
def edges(mode, mixed, piece, s):
    return tuple(
        (len(word(s[1], mixed, piece, j)), j, change(mode, s, j)) for j in range(10)
    )


def minima(mode, data, s=START):
    """Mixed-width exact optimum and all ties on the short probes."""

    @cache
    def solve(i, q):
        if i == len(data):
            return 0, [()]
        found = []
        for w in WIDTHS[True]:
            if i + w > len(data):
                continue
            for price, j, t in edges(mode, True, data[i : i + w], q):
                extra, paths = solve(i + w, t)
                found.append((price + extra, (w, j), paths))
        opt = min(row[0] for row in found)
        return opt, [(a, *path) for c, a, paths in found if c == opt for path in paths]

    result = solve(0, s)
    solve.cache_clear()
    return result


def cheapest(mode, data, s):
    length, paths = minima(mode, data, s)
    assert all(len(emit(mode, True, data, path, s)[0]) == length for path in paths)
    return {"bits": length, "initial": s, "path": paths[0]}


def put_min(dest, key, value):
    if key not in dest or value < dest[key]:
        dest[key] = value


def before(mode, mixed):
    """Cheapest to first cut at or after the trigger, paying 4 per incoming byte."""
    widths = WIDTHS[mixed]
    a = max(widths)
    h = head(mode)
    data = h + (255,) * (a - 1)
    dp = [
        {s: 4 * i for s in states(mode)} if i < a else {} for i in range(len(data) + 1)
    ]
    for i in range(len(h)):
        for s, base in dp[i].items():
            for w in widths:
                for price, _, t in edges(mode, mixed, data[i : i + w], s):
                    put_min(dp[i + w], t, base + price)
    return dp[len(h) :]


def after(mode, mixed, bit, k):
    """From each possible cut, with a credit of 4 per outgoing byte."""
    widths = WIDTHS[mixed]
    a = max(widths)
    end = (255,) * k + ENDS[mode][bit]
    data = end + head(mode)[: a - 1]
    dp = [None] * len(end) + [{s: -4 * i for s in states(mode)} for i in range(a)]
    for i in reversed(range(len(end))):
        dp[i] = {
            s: min(
                price + dp[i + w][t]
                for w in widths
                for price, _, t in edges(mode, mixed, data[i : i + w], s)
            )
            for s in states(mode)
        }
    return dp[:a]
