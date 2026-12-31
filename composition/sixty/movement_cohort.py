"""One expensive cohort, a depth limit, and its last disclosure date."""

import argparse
import json
import subprocess
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

from ..fiftyseven.rightsets import read


def initial():
    from ..thirtytwo.larch import R

    # Check compatibility before touching action data. Never admit new tapes
    # into the calibration of the old policies.
    checked = []
    for path in sorted(R.glob("larch3-A*-B*.*")):
        v = int(path.name.split("-A")[1].split("-")[0])
        if v == 32 or v > 38:
            checked.append(
                [
                    path.name,
                    sorted(
                        str(f.relative_to(R))
                        for f in path.glob("**/prefix-*/native.tsv")
                    ),
                ]
            )

    from ..fiftyfive.savedbit import ALL, archive, policy

    clients = read("latereward")
    old = read("paidguards", 59)["temporal"]
    data = []
    hist = Counter()
    held = [0, 0, 0]
    for key, registered, (name, total, train, reserve) in zip(
        ALL, archive()[0], clients["cohorts"], strict=True
    ):
        assert key == name and len(registered) == 40
        high = []
        for *_, saved in registered:
            a = saved[0]
            cut, quote = a[-1]
            price = a[3] + a[5]
            assert (
                a[4] == [41] and cut == a[0] == 1 and a[1] == 2 and price == 3 + quote
            )
            hist[price] += 1
            if quote > 15:
                high.append(int(quote == 16))
            for reward, act in zip((6, 9, 10, 12), policy(quote), strict=True):
                choose = act or (reward == 10 and price == 19)
                assert (2 * reward - price) * choose == max(0, 2 * reward - price)
        assert len(high) == total["H"] and sum(high) == total["gap"] <= 1
        data.append([key, len(high), high.index(1) if any(high) else -1])
        if train["gap"]:
            held[0] += reserve["H"]
            held[1] += reserve["gap"]
        else:
            held[2] += reserve["gap"]
    assert sorted(hist.items()) == list(map(tuple, clients["population"]))
    assert held == old["trained"] == [6, 0, 2]
    h = sorted(s for _, s, _ in data)
    assert h == old["sizes"] and sum(h) == 97 and 6 == sum(t >= 0 for _, _, t in data)
    assert records(tuple(h), 6) == 185464547 == old["count"]
    control = [old[a] for a in ("bits", "adaptive", "atomic", "single")]
    assert control == [28, 29, 31, 96]
    return {
        "inspected": checked,
        "physical": data,
        "reserve": held,
        "controls": control,
    }


def bits(m):
    return (m - 1).bit_length() if m else 0


@cache
def records(h, k):
    if not k:
        return 1
    if k > len(h):
        return 0
    return records(h[1:], k) + h[0] * records(h[1:], k - 1)


def unpack(n):
    return tuple(n >> i & 15 for i in range(0, n.bit_length(), 4))


def drop(h, p):
    return h[: h.index(p)] + h[h.index(p) + 1 :]


def add(h, p):
    return tuple(sorted(h + (p,))) if p else h


def cap(s):
    return 3 if s == 4 else 4 if s <= 10 else 5


def planner(z):
    shots = {(unpack(h), p, k, b, q, t): (i, m) for h, p, k, b, q, t, i, m in z["shot"]}
    hidden = {(tuple(H), k, b, l): (i, m) for k, b, l, i, m, *H in z.get("hidden", [])}
    assert len(shots) == len(z["shot"]) and len(hidden) == len(z.get("hidden", []))
    return shots, hidden


def certify(z, control):
    shots, hidden = planner(z)
    H = tuple(sorted(s for _, s, _ in control["physical"]))
    seen = set()
    used = set()

    def check(h, p, k, b, q, t=1):
        if q < 0:
            assert not t and q == -1
            q, t, b = 0, 1, b - 1
        assert b >= 0 and 0 <= k <= len(h) + bool(p)
        if not k:
            return
        if k == len(h) + bool(p):
            ask = bits(p)
            assert ask <= q or (not t and ask == q + 1)
            assert sum(map(bits, h)) + ask + int(ask > q) <= b
            return
        if not p:
            q, t = 0, 1
        key = h, p, k, b, q, t
        if key in seen:
            return
        seen.add(key)
        i, m = shots[key]
        if i == 15:
            r, s = h, p
            check(h, 0, k - 1, b - 1 - bits(m), q - 1 - bits(m), t)
            check(h, p - m, k, b - 1, q - 1, t)
        else:
            s = h[i]
            r = add(drop(h, s), p)
            check(drop(h, s), p, k - 1, b - 1 - bits(m), q, t)
            check(add(drop(h, s), s - m), p, k, b - 1, q, t)
        assert 0 < m <= s
        assert records(add(h, p), k) == m * records(r, k - 1) + records(
            add(r, s - m), k
        )

    def opened(p, s, same, q, t=1):
        h = drop(H, p)
        if same:
            assert p == s
            check(h, 0, 5, 25, q - 4, t)
            check(h, p - 8, 6, 28, q - 1, t)
        else:
            r = drop(h, s)
            check(r, p, 5, 25, q, t)
            check(add(r, s - 8), p, 6, 28, q, t)

    def blind(h, k, b, l):
        sizes = tuple(x >> 3 for x in h)
        assert b >= 0 and 0 <= k <= len(h)
        if not k:
            return
        if k == len(h):
            assert all(bits(x >> 3) <= x % 8 for x in h)
            assert sum(map(bits, sizes)) <= b
            return
        if l <= 0:
            for x in h:
                check(drop(sizes, x >> 3), x >> 3, k, b, x % 8)
            return
        key = h, k, b, l
        if key in used:
            return
        used.add(key)
        i, m = hidden[key]
        p, q = divmod(h[i], 8)
        d = bits(m)
        assert 0 < m <= p and d + 1 <= q
        r = h[:i] + h[i + 1 :]
        blind(r, k - 1, b - 1 - d, l - 1 - d)
        v = add(r, 8 * (p - m) + q - 1) if m < p else r
        blind(v, k, b - 1, l - 1)
        assert records(sizes, k) == m * records(drop(sizes, p), k - 1) + records(
            tuple(x >> 3 for x in v), k
        )

    for p, a, b in z.get("price", []):
        assert a == b == cap(p)
        check(drop(H, p), p, 6, 29, b)
    for p, s, same, a, b in z.get("open", []):
        assert a == cap(p) and b == a + (p == s == 10 and not same)
        opened(p, s, same, b)
    if "gap" in z:
        opened(10, 10, False, 4, 0)
        blind(tuple(8 * s + cap(s) for s in H), 6, 29, 24)
    assert seen == set(shots) and used == set(hidden)
    return [len(seen), len(used)]


def play(z, control, mark):
    shots, hidden = planner(z)
    data = control["physical"]
    # Physical ranks in ascending archive order. Reinsert ties by original index.
    groups = {i: (s, cap(s), r) for i, (_, s, r) in enumerate(data)}
    tape = []

    def rank(i, m, r):
        assert 0 <= r < m
        tape.extend([i, (r >> d) & 1] for d in reversed(range(bits(m))))

    k = 6
    j = None
    while k:
        assert k == sum(r >= 0 for _, _, r in groups.values())
        if len(groups) == k:
            for i, (p, _, r) in sorted(groups.items()):
                rank(i, p, r)
            break
        b = 29 - len(tape)
        if b > 5:
            order = sorted(groups, key=lambda i: (groups[i][:2], i))
            board = tuple(8 * groups[i][0] + groups[i][1] for i in order)
            w, m = hidden[board, k, b, b - 5]
            i = order[w]
        else:
            if j is None:
                j = mark if mark in groups else min(groups)
            order = sorted(
                (i for i in groups if i != j), key=lambda i: (groups[i][0], i)
            )
            p, q, _ = groups.get(j, (0, 0, -1))
            h = tuple(groups[i][0] for i in order)
            w, m = shots[h, p, k, b, q, 1]
            i = j if w == 15 else order[w]
        p, q, r = groups.pop(i)
        yes = 0 <= r < m
        tape.append([i, int(yes)])
        if yes:
            rank(i, m, r)
            k -= 1
        elif p > m:
            groups[i] = (p - m, q - 1, r - m if r >= 0 else -1)
    n = len(tape)
    f = sum(i == mark for i, _ in tape)
    assert n <= 29 and f <= cap(data[mark][1])
    return [mark, n, f, n + 2 * f, tape]


def run(exe, index):
    control = initial()
    keys = [(0, 4, 5, 7, 8), (9, 10, 11, 15), (-1, -2)][index]
    data = defaultdict(list)
    for line in subprocess.check_output([exe, *map(str, keys)], text=True).splitlines():
        p, *rest = line.split()
        if p.isdigit():
            rest.insert(0, p)
            p = "shot"
        data[p].append(list(map(int, rest)))
    count = certify(data, control)
    physical = [play(data, control, j) for j in range(11)] if index == 2 else []
    return {"archive": control, "decisions": count, "game": data, "tape": physical}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--bin", required=True)
    p.add_argument("--index", required=True, type=int, choices=range(3))
    a = p.parse_args()
    Path(a.out).write_text(
        json.dumps(run(a.bin, a.index), sort_keys=True, separators=(",", ":")) + "\n"
    )
