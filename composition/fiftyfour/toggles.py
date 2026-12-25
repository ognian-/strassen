"""Re-encode the entire binary sum, or replace pairs by Gray counters."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._lights import Lights, value

MAIN = "bdefhk"
KEYS = MAIN + "omail"


def norm(R):
    """Translation fixes b. The five differences are independent.
    Fix the first label outside their span to the sixth unit."""
    W = dict(zip(MAIN, [0, 1, 2, 4, 8, 16], strict=True))
    count = Counter()
    options = []
    U = [Counter() for _ in R]
    rows = {j: [] for j in KEYS}
    for t, M in enumerate(R):
        for s, n in M.items():
            r = max(s, key=KEYS.index)
            rows[r].append((s.replace(r, ""), t, n))

    def visit(i):
        count[i] += 1
        if i == len(KEYS):
            options.append([W[j] for j in KEYS[6:]])
            return
        j = KEYS[i]
        B = [(value(W, s), t, n) for s, t, n in rows[j]]
        for x in [W[j]] if i < 6 else range(64 if max(W.values()) >= 32 else 33):
            done = []
            for a, t, n in B:
                if U[t][a ^ x] + n > 2:
                    break
                done.append((a ^ x, t, n))
                U[t][a ^ x] += n
            else:
                W[j] = x
                visit(i + 1)
                if i >= 6:
                    del W[j]
            for a, t, n in done:
                U[t][a] -= n

    visit(0)
    return sorted(count.items()), options


def special(opt, R):
    W = dict(zip(KEYS, [0, 1, 2, 4, 8, 16, *opt], strict=True))

    def y(s):
        return value(W, s)

    X, Y = ("k", "h") if W["k"] == W["o"] else ("h", "k")
    I, L = ("i", "l") if y("a" + X) == y("ei") else ("l", "i")
    Z = {"h": "m", "k": "o"}
    assert y("a" + X) == y("e" + I)
    assert y("a" + Y + Z[Y]) == y("e" + Y + L)
    top = {y(s) for s in R[0] if R[0][s] == 2}
    assert len(top) == 6
    two = {y(s) for s in R[1] if R[1][s] == 2}
    assert len(two) == 17
    # In any translation of the normalized system, read off the forced
    # radius-two states, including all double continuations.
    checks = []
    for tr in range(64):
        D = two.copy()
        M = Counter()
        for s, n in R[2].items():
            M[y(s)] += n
        for s in R[1]:
            for j in KEYS:
                if (
                    (tr ^ W[j])
                    and M[y(s + j)] == 2
                    and any(sorted(v) == sorted(s + j) for v in R[2])
                ):
                    D.add(y(s))
        checks.append((tr, len(D)))
    small = [(tr, n) for tr, n in checks if n <= 22]
    assert all(tr in [W[X], W[Y]] for tr, _ in small)
    return [X, Y, I, L, small, sorted(Counter(n for tr, n in checks).items())]


def run(times, inputs):
    g = Lights()
    R = [
        Counter({s: n for s, n in T.items() if set(s) <= set(KEYS)})
        for T in g.classes[1:]
    ]
    counts, A = norm(R)
    assert len(A) == 8
    words = "\n".join(s for T in R for s in T.elements())
    with TemporaryDirectory() as d:
        path = Path(d) / "gray"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                Path(__file__).with_name("graymoves.cpp"),
                "-o",
                path,
            ]
        )
        answer = check_output([path], text=True, input=words)
    trials = [list(map(int, x.split())) for x in answer.splitlines()]
    assert len(trials) == 4 and all(x[-1] == 0 for x in trials)
    return {
        "columns": KEYS,
        "words": [sorted(T.items()) for T in R],
        "counts": counts,
        "normal": [[a, special(a, R)] for a in A],
        "gray": trials,
    }
