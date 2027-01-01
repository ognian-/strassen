"""Lower envelopes of all three binary answers and explicit price witnesses."""

from fractions import Fraction
from functools import lru_cache
from itertools import product
from pathlib import Path
from subprocess import PIPE
from subprocess import run as invoke
from tempfile import TemporaryDirectory

from .horizons import emit
from .horizons_flags import BASE, M, old

FOUR = (0, 1, 3, 6)
LATER = (2, 4, 5)
FIVE = (0, 1, 2, 3, 4)
ARMS = ((FIVE, (1, 2)), (FIVE, (2, 3)), (FIVE, (2, 4)), (FOUR, (1, 2)))


def weight(rows):
    return sum(w for v, w in rows)


def pure(rows):
    return all(all(v) for v, w in rows)


def group(data, A):
    return [(v, w) for v, w in data if all(v[i] for i in A)]


def ident(rows, A):
    acc = {tuple(v[i] for i in A) for v, w in rows if all(v)}
    rej = {tuple(v[i] for i in A) for v, w in rows if not all(v)}
    assert rej <= acc
    return rej


def direct(data):
    @lru_cache(None)
    def arrive(A):
        predecessors = [tuple(i for i in A if i != j) for j in A]
        return min(
            (arrive(S) + weight(group(data, S)) for S in predecessors),
            default=0,
        )

    base = group(data, FOUR)
    assert arrive(FOUR) + weight(base) + M == arrive(FIVE) + M == BASE
    assert all(sum(x > 0 for x in v) != 6 for v, w in data)
    veto = ident(base, FOUR)
    check = {}
    for j in LATER:
        nextset = group(base, [j])
        ident(nextset, (*FOUR, j))
        assert ident(nextset, FOUR) == veto
        assert weight(nextset) == M
        Q = {}
        for v, w in nextset:
            sig = tuple(v[i] for i in FOUR)
            Q[sig] = Q.get(sig, 0) + w
        if check:
            assert Q == check
        check = Q
    ident(group(data, FIVE), FIVE)
    return [weight(base), len(veto), len(check)]


def flag(rows, j, m):
    left = []
    right = []
    for v, w in rows:
        (left if m >> (v[j] - 1) & 1 else right).append((v, w))
    return left, right


def later(rows, A):
    if pure(rows):
        return [(0, 0, [])]
    m = weight(rows)
    asks = [(0, m, [])] if len(A) == 5 else []
    if len(A) == 4:
        for j in LATER:
            D = group(rows, [j])
            for a, b, v in later(D, (*A, j)):
                asks.append((a, b + m, ["ordinary", j + 1, *v]))
    for j in A:
        k = sum(
            1 << (i - 1)
            for i in range(1, 5)
            if all(all(v) for v, w in rows if v[j] == i)
        )
        keep, others = flag(rows, j, k)
        if not keep or not others:
            continue
        bill = weight(others)
        if len(A) == 4:
            bill += weight(group(others, [LATER[0]]))
        asks.append((m, bill, ["last", j + 1, k]))
    return asks


def branch(data, A, code):
    if pure(data):
        return [(0, 0, [])]
    pay = 0
    j, off = divmod(code, 100)
    if j:
        assert j - 1 in LATER and A == FOUR
        pay = weight(data)
        A = (*A, j - 1)
        data = group(data, [j - 1])
    i, k = divmod(off, 8)
    if not k:
        assert len(A) == 5
        return [(0, pay + weight(data), [j])]
    assert i in A
    a, b = flag(data, i, k)
    return [
        (weight(data) + u + v, pay + t + w, [j, i + 1, k, p, q])
        for (u, t, p), (v, w, q) in product(later(a, A), later(b, A))
    ]


def replay(rows, A, T, winner):
    x, y, mask, u, v = winner
    sets = [[], []]
    for q, w in rows:
        a, b = [q[j - 1] - 1 for j in T]
        sets[int(not (mask >> (4 * a + b) & 1))].append((q, w))
    choices = [branch(c, A, i) for c, i in zip(sets, (u, v), strict=True)]
    return next(
        [p, q] for (a, b, p), (d, e, q) in product(*choices) if (a + d, b + e) == (x, y)
    )


def parse(text):
    data = old(56, "rankflag")["masses"]
    checks = direct(data)
    lines = iter(text.splitlines())
    arms = []
    families = []
    for A, T in ARMS:
        S = group(data, A)
        n = weight(S)
        end = M + (n if A == FOUR else 0)
        hull = [list(map(int, next(lines).split())) for i in range(int(next(lines)))]
        for t, line in enumerate(hull):
            x, y, *_ = line
            families.append(
                (Fraction(M * (end - y), n), Fraction(M * x, n), len(arms), t)
            )
        arms.append(
            {
                "sites": [i + 1 for i in A],
                "first": T,
                "hull": hull,
                "exposure": n,
                "baseline": end,
            }
        )
    assert next(lines, None) is None
    intervals = []
    for a, b, k, t in families:
        if any(c > a and d == b for c, d, _, _ in families):
            continue
        start = max(
            [Fraction(0)] + [(c - a) / (d - b) for c, d, _, _ in families if d > b]
        )
        stop = min(
            ((c - a) / (d - b) for c, d, _, _ in families if d < b), default=None
        )
        if stop is not None and stop <= start:
            continue
        A, T = ARMS[k]
        entry = arms[k]["hull"][t]
        info = replay(group(data, A), A, T, entry)
        intervals.append([start, k, t, stop, a, b, info])
    intervals.sort()

    def f(x):
        return None if x is None else [x.numerator, x.denominator]

    return {
        "checks": checks,
        "arms": arms,
        "prices": [
            [f(start), f(stop), f(a), f(b), k, t, info]
            for start, k, t, stop, a, b, info in intervals
        ],
    }


def run():
    data = old(56, "rankflag")["masses"]
    args = (
        str(len(data))
        + "\n"
        + "\n".join(" ".join(map(str, [*x, w])) for x, w in data)
        + "\n"
    )
    with TemporaryDirectory() as d:
        path = Path(d) / "envelope"
        invoke(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(path),
            ],
            check=True,
        )
        return parse(
            invoke([str(path)], input=args, text=True, stdout=PIPE, check=True).stdout
        )


if __name__ == "__main__":
    emit(run)
