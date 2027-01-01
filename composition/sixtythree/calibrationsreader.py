"""LXIII. LXI reader with paid skew at reserve gap one and the raised ceiling."""

from collections import Counter
from itertools import product
from math import isqrt

from ..fiftysix.roundlimit import batch, patterns
from ._write import emit

L = 64
CROSS = ("1", "01", "001", "11")
LEAVES = ("000", "001", "01", "10", "11")
CODES = {tuple(int(x.startswith(y)) for y in CROSS): x for x in LEAVES}


def reserve(m):
    return max(6, 6 + isqrt((m - 1) // 2) if m else 0)


def read(n, ask):
    def clean(w, k):
        m = n - len(w)
        k = max(0, k)
        assert k <= m
        r = min(k, m - k)
        pairs, tail = divmod(m - k - r, 5)
        for g in [1] * (k - r) + [2] * r + [2, 3] * pairs + [1] * tail:
            reply = ask(batch(w, g, False), "truth")
            w += next(x for x, v in patterns(g).items() if v == reply)
        return w, True

    w = ""
    d = s = 0
    chain = 2
    while True:
        t = len(w)
        m = n - t
        assert d <= s
        b = reserve(m)
        finish = m < L + 6
        if d and (finish or d >= b + L):
            g = min(d, L)
            assert m >= g
            i = t - d
            reply = ask(
                tuple(w[:u] + "1" for u in range(i, i + g)),
                "final" if finish else "partial",
                (t, d, s, g),
            )
            if reply != tuple(map(int, w[i : i + g])):
                return clean(w[:i], 2 * d - s + g)
            s -= g
            d -= g
            chain = 2
            continue
        if finish:
            break
        boot = s < b
        if s < 4:
            g, mode = 1, "full"
        elif boot and d == s - 1:
            g, mode = 3, "cross"
        elif boot:
            g, mode = 2, "chain" if d == s else "full"
        elif d == s:
            g, mode = chain, "chain"
        elif d >= s - 4:
            g, mode = 3, "cross"
        else:
            g, mode = 2 if s == b else 3, "full"
        P = (
            tuple(w + x for x in CROSS)
            if mode == "cross"
            else batch(w, g, mode == "chain")
        )
        assert len(P) <= s + 1
        reply = ask(P, "boot_" + mode if boot else mode)
        chain = 2
        if mode == "chain":
            if -1 in reply or sum(reply) > 1:
                return clean(w, 1)
            if any(reply):
                x = "0" * reply.index(1) + "1"
            else:
                x = "0" * g
                if not boot:
                    chain = 3 if g == 2 else 6
        else:
            x = (
                CODES.get(reply)
                if mode == "cross"
                else next((x for x, v in patterns(g).items() if v == reply), None)
            )
            if x is None:
                return clean(w, 1)
        w += x
        s += 2 * len(x) - len(P)
        d = len(x) - x.rfind("1") if "1" in x else d + len(x)
        assert d <= s and (boot or s >= b)
    while len(w) < n:
        a, b = ask((w + "1", w + "1"), "pair")
        if a < 0 or a != b:
            return clean(w, n - len(w))
        w += str(a)
    return w, False


def trial(word, pos=-1, error=0, stats=None):
    n = len(word)
    calls = rounds = 0
    modes = Counter()
    checks = []

    def ask(P, mode, check=None):
        nonlocal calls, rounds
        if check:
            checks.append([*check, calls])
        reply = [int(word.startswith(p)) for p in P]
        if calls <= pos < calls + len(P):
            if stats is not None:
                stats[mode, error] += 1
            j = pos - calls
            reply[j] = -1 if error else 1 - reply[j]
        calls += len(P)
        rounds += 1
        modes[mode] += 1
        return tuple(reply)

    w, spent = read(n, ask)
    assert w == word and calls + (4 if spent else 7) <= 2 * n + 7
    return [calls, rounds, spent, dict(sorted(modes.items())), checks]


def directed(n, stop):
    # A two-letter positive at each skew batch until the threshold.
    word = "0" * n
    probes = {}
    first = []
    count = 0

    def ask(P, mode, check=None):
        nonlocal count, word
        if mode == "boot_full":
            t = len(P[0]) - 1
            if len(P) == 1:
                word = word[:t] + "1" + word[t + 1 :]
        if mode in ("cross", "boot_cross"):
            t = len(P[0]) - 1
            if mode == "boot_cross" or t < stop:
                word = word[: t + 1] + "1" + word[t + 2 :]
        if mode == "partial" and not first:
            first.extend([*check, count])
        for i, p in enumerate(P):
            if word.startswith(p[:-1]):
                probes.setdefault(len(p), count + i)
        s = word
        count += len(P)
        return tuple(int(s.startswith(p)) for p in P)

    w, _ = read(n, ask)
    assert w == "".join(word)
    clean = trial(w)
    if not first:
        return [n, stop, clean]
    t, d, _s, _g, _q = first
    k = t - d
    # Change the oldest proposed letter. On its original direct test
    # suppress this change by one flip. The partial bill is now due.
    v = w[:k] + str(1 - int(w[k])) + "0" * (n - k - 1)
    j = probes[k + 1]
    repaired = trial(v, j)
    assert repaired[4][0] == first and len(repaired[4]) == 1 and repaired[2]
    assert repaired[3]["truth"] > 0
    return [n, stop, clean, j, repaired]


def run():
    data = []
    for n in (7, 105, 182):
        words = (
            map("".join, product("01", repeat=n))
            if n == 7
            else ["0" * n, "1" * n, ("001" * n)[:n], "0" * (n - 1) + "1"]
        )
        stats = Counter()
        rows = []
        for w in words:
            q, r, *_ = trial(w)
            worst = max(
                (trial(w, i, j, stats)[1], i, j) for i in range(q) for j in (0, 1)
            )
            rows.append([q, r, *worst])
        data.append([n, rows, [[*a, b] for a, b in sorted(stats.items())]])
    return {
        "codes": [[x, *k, 9 - 4 * len(x)] for k, x in CODES.items()],
        "all": data,
        "late": [directed(n, p) for n in (512, 2048) for p in (n // 3, 3 * n // 4, n)],
    }


if __name__ == "__main__":
    emit(run)
