"""Marked continuations, changes of gain and arbitrary corruptions."""

import json
from argparse import ArgumentParser
from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, pairwise, product
from pathlib import Path

from ..fiftynine.closures import matrix, times, tr
from ..fiftynine.jacobi import PAIR, Group, area

ARCHIVE = Path(__file__).resolve().parents[2] / "artifacts/campaign59"
DIRS = [(i, 1) for i in range(13)] + [(1, 0)]
PRIORITY = [0, 1, 2, 4, 11] + [i for i in range(14) if i not in (0, 1, 2, 4, 11)]
RIVALS = list(combinations(range(4), 2))


def quartet():
    data = json.loads((ARCHIVE / "colourcheck.json").read_text())["quartet"]["readings"]
    mats = [matrix(w) for w, *_ in data if len(w) == 202]
    assert len(mats) == 4 and len({tr(m) for m in mats}) == 1
    return mats


def ratio(mats):
    q = [[area(m, v, 13) for m in mats] for v in DIRS]
    assert all(all(row) for row in q)
    return [
        [tuple(a * pow(b, -1, 13) % 13 for a, b in zip(u, v, strict=True)) for u in q]
        for v in q
    ]


def greedy(mats, e, cap=30000):
    """One pivot stores pair names, ratio to last reply, and two lie counts."""
    b = ratio(mats)
    inv = [0] + [pow(i, -1, 13) for i in range(1, 13)]
    ban = [
        [sum(1 << j for j, z in enumerate(row) if z[i] == z[k]) for i, k in RIVALS]
        for row in b
    ]
    work = [()]
    parents = {(): None}
    uses = Counter()
    for s in work:
        mask = 0
        for p, _, groups in s:
            for m, _, _ in groups:
                mask |= ban[p][m]
        q = next((x for x in PRIORITY if not (mask >> x) & 1), None)
        if q is None or len(work) > cap:
            path = []
            while parents[s]:
                s, x, y = parents[s]
                path.append([x, y])
            return {
                "states": len(work),
                "failed": q is None,
                "path": path[::-1],
                "closed": False,
            }
        uses[q] += 1
        future = [[] for _ in range(13)]
        for p, y, groups in s:
            tags = [[] for _ in range(13)]
            for m, u, v in groups:
                i, j = RIVALS[m]
                a, bx = (b[p][q][k] * y % 13 for k in (i, j))
                assert a != bx and a and bx
                if u < e:
                    tags[bx].append((m, u + 1, v))
                if v < e:
                    tags[a].append((m, u, v + 1))
            for z, t in enumerate(tags):
                if t:
                    future[z].append((p, y * inv[z] % 13, tuple(t)))
        new = (q, 1, tuple((i, 0, 0) for i in range(len(RIVALS))))
        for z in range(1, 13):
            nxt = (*future[z], new)
            if nxt not in parents:
                parents[nxt] = (s, q, z)
                work.append(nxt)
    return {
        "states": len(work),
        "closed": True,
        "uses": sorted(uses.items()),
        "edges": 12 * len(work),
        "max_pivots": max(map(len, work)),
    }


def scan(mats):
    rows = []
    for d in range(7):
        for letters in product("abAB", repeat=d):
            w = "".join(letters)
            t = [tr(times(m, matrix(w))) for m in mats]
            if all(x % 2 for x in t):
                rows.append([w, [abs(2 - x) for x in t], [(2 - x) % 13 for x in t]])

    def first(col):
        return next(v for v in rows if len(set(v[col])) == 4)

    return {
        "integer": first(1),
        "residue": first(2),
        "through_two": [v for v in rows if len(v[0]) <= 2],
    }


def transported(mats):
    checks = []
    for w, v in [
        ("aa", (1, 0)),
        ("bb", (0, 1)),
        ("abbA", (1, 1)),
        ("Abba", (-1, 1)),
        ("BBaabb", (1, 2)),
    ]:
        q = [area(m, v, 13) for m in mats]
        delta = [(2 - tr(times(m, matrix(w)))) % 13 for m in mats]
        assert delta == [
            (2 - tr(m)) * (1 - 4 * u) % 13 for m, u in zip(mats, q, strict=True)
        ]
        checks.append([w, v, q, delta])
    return checks


def records(travel=(1, -1)):
    cuts = json.loads((ARCHIVE / "jacobi.json").read_text())["eight"]["cuts"]
    return [
        (
            h,
            (k - i) * s % 8,
            tuple(cuts[h][(i + d * s) % 8][a] for d in range(8) for a in range(2)),
        )
        for h, i, s in product(range(2), range(8), travel)
        for k in range(8)
        if cuts[h][k][0] == 0
    ]


def gains(n):
    full = (1 << 16 * n) - 1
    base = full // 65535

    def expand(z):
        for k in [8, 4, 2, 1]:
            z |= z >> k
        return (z & base) * 65535

    return full, expand


def decision(table, s=0, lie=False, field=0):
    """Minimax depth. Hidden history, common rotations and unknown gain."""
    full, expand = gains(len(table))
    masks = [
        sum(65535 << (16 * i) for i, u in enumerate(table) if u[field] == h)
        for h in sorted({v[field] for v in table})
    ]
    cols = range(16)
    answers = [[0] * 17 for _ in cols]
    for x, row in enumerate(table):
        for j, u in enumerate(row[2]):
            for k in range(1, 17):
                answers[j][k * u % 17] |= 1 << (x * 16 + k - 1)

    def done(z):
        return any(z & m == z for m in masks)

    @cache
    def win(b, d):
        if done(b[-1]):
            return -1
        if d == 0:
            return None
        if lie and (not done(b[0]) and d <= 2 or b[0] and d == 1):
            return None
        if not lie:
            b = (b[0], *(v | expand(u) for u, v in pairwise(b)))
        for j in cols if b[0] != full else [0, 1]:
            for m in answers[j] if b[0] != full else answers[j][:2]:
                if lie:
                    z = (b[0] & m, (b[-1] & m) | b[0])
                else:
                    z = tuple(v & m for v in b)
                if win(z, d - 1) is None:
                    break
            else:
                return j
        return None

    assert not (lie and s)
    root = (full,) * (s + 1 + int(lie))
    for d in range(1, 9):
        x = win(root, d)
        if x is not None:
            break
    else:
        raise AssertionError
    nxt = []
    for y in range(2):
        m = answers[x][y]
        b = (m, full) if lie else (m,) * (s + 1)
        nxt.append(win(b, d - 1))
    result = {"cost": d, "first": x, "next": nxt, "checks": win.cache_info().misses}
    win.cache_clear()
    return result


def fixed(table, changes=0, delete=0, field=0):
    """Pairwise schedules, storing all possible ratios in blocks of 16 bits."""
    conflicts = [
        (a[-1], b[-1]) for a, b in combinations(table, 2) if a[field] != b[field]
    ]
    full, expand = gains(len(conflicts))
    good = [0] * 16
    for i, (a, b) in enumerate(conflicts):
        for j, (x, y) in enumerate(zip(a, b, strict=True)):
            if x * y:
                good[j] |= 1 << (16 * i + x * pow(y, -1, 17) % 17 - 1)
            elif x == y:
                good[j] |= 65535 << (16 * i)
    assert not (changes and delete)

    def feasible(w):
        z = [full] * (changes + delete + 1)
        for q in w:
            m = good[q]
            if changes:
                for i in range(changes, 0, -1):
                    z[i] = (z[i] | expand(z[i - 1])) & m
            if delete:
                for i in range(delete, 0, -1):
                    z[i] = (z[i] & m) | z[i - 1]
            z[0] &= m
        return not z[-1]

    trials = []
    for d in range(1, 9):
        n = 0
        for first in [0, 1]:
            words = (
                product(range(16), repeat=d - 1)
                if changes
                else combinations_with_replacement(range(first, 16), d - 1)
            )
            for w in words:
                n += 1
                if feasible((first, *w)):
                    return {"cost": d, "word": [first, *w], "trials": [*trials, n]}
        trials.append(n)
    raise AssertionError


def large_lies(mats):
    b = ratio(mats)
    rows = []
    for i in range(4):
        ok = {
            (p, q)
            for p, q in combinations(range(14), 2)
            if b[p][q].count(b[p][q][i]) == 1
        }

        def choices(k, ok=ok):
            return [
                w
                for w in combinations(range(14), k)
                if all(t in ok for t in combinations(w, 2))
            ]

        assert not choices(7)
        rows.append(choices(6))
    opened = set.intersection(
        *[{pair for w in c for pair in combinations(w, 2)} for c in rows]
    )
    return {"six": rows, "open": sorted(opened)}


def signed():
    group = Group()
    frames = tuple(group.frame(group.words.index(w)) for w in ("BC", "CB"))
    orbit = group.orbit(frames)

    def action(fs, w):
        return tuple(group.action(f, w) for f in fs)

    def sig(fs, power):
        def read(f, w):
            k = group.read(f, w)
            for _ in range(power):
                k = group.times[k][k]
            return group.tr[k]

        return tuple(tuple(read(f, w) for f in fs) for w in PAIR)

    x, y = (1, 1), (2, 2)
    c = x + y + (-1, -1, -2, -2)
    assert all(action(f, (1, 2, 1)) == action(f, (2, 1, 2)) for f in orbit)
    assert all(action(action(f, y), x) == action(f, x + y) for f in orbit)
    out = []
    for power in range(3):
        data = []
        for motion in [x, y, x + y, y + x, c]:
            d = Counter()
            for f in orbit:
                a, b = sig(f, power), sig(action(f, motion), power)
                d[a, b] += 1
            data.append(
                [
                    motion,
                    len(d),
                    sum(v for (a, b), v in d.items() if a != b),
                    sum(v for (a, b), v in d.items() if sorted(a) != sorted(b)),
                    sig(action(frames, motion), power),
                ]
            )
        out.append([power, sig(frames, power), data])
    return out


def commutator(mats):
    x, y = "aa", "bb"
    c = x + y + "AABB"
    assert matrix("aba") == matrix("bab")
    assert matrix(c) == (13, 8, 8, 5)
    assert times(matrix(x), matrix(y)) == matrix(x + y)
    chart = []
    for w in ("", x, y, x + y, y + x, c):
        P = [times(m, matrix(w)) for m in mats]
        chart.append(
            [
                w,
                [(2 - tr(m)) % 13 for m in P],
                [abs(2 - tr(m)) for m in P],
                [
                    None
                    if tr(m) % 13 == 2
                    else [area(m, v, 13) for v in [(1, 0), (1, 2)]]
                    for m in P
                ],
            ]
        )
    pair = []
    for v in ("", "aa", "bb", "AA", "BB", "aabb"):
        pair.append([v, *[abs(2 - tr(matrix(u + v))) for u in (x + y, y + x)]])
    return {"chart": chart, "pair": pair}


def set_distances(mats):
    u, w = (1, 0), (1, 2)
    positions = [(area(m, u, 13), area(m, w, 13)) for m in mats]

    def distance(x, y):
        return min((x - y) % 13, (y - x) % 13)

    def radius13(a, b, common):
        return min(
            max(distance(g * x, h * y) for x, y in zip(a, b, strict=True))
            for g, h in product(range(1, 13) if common else [1], repeat=2)
        )

    t = records()

    def radius17(x, y):
        return min((x - y) % 17, (y - x) % 17)

    return {
        "known13": min(radius13(a, b, False) for a, b in combinations(positions, 2)),
        "common13": min(radius13(a, b, True) for a, b in combinations(positions, 2)),
        "known17": min(
            radius17(a[2][1], b[2][1]) for a, b in combinations(t, 2) if a[0] != b[0]
        ),
    }


def four_lies(mats):
    q = [[area(m, v, 13) for m in mats] for v in DIRS]
    # The full set has pairwise colour multiplicity two at most.
    maximum = max(
        max(Counter(row[i] * pow(row[j], -1, 13) % 13 for row in q).values())
        for i, j in RIVALS
    )
    signals = [
        [
            sum(
                1 << (12 * i + (y * pow(c, -1, 13) % 13) - 1) for i, c in enumerate(row)
            )
            for y in range(1, 13)
        ]
        for row in q
    ]
    masks = [4095 << (12 * i) for i in range(4)]
    full = (1 << 48) - 1

    def done(a):
        return any(a & t == a for t in masks)

    def solve(p, h):
        @cache
        def rec(z, d):
            if done(z[-1]):
                return True
            if d == 0:
                return False
            t = 8 - d
            for i in range(min(5, max(t + 1, 0))):
                if z[i] and not done(z[i] | z[min(t - i, 4)]):
                    return False
            order = [p] if d == 10 else ([h] if d == 9 else PRIORITY)
            for column in order:
                for m in signals[column][:1] if d == 10 else signals[column]:
                    nxt = tuple((a & m) | b for a, b in zip(z, (0, *z)))
                    if not rec(nxt, d - 1):
                        break
                else:
                    return True
            return False

        won = rec((full,) * 5, 10)
        return [p, h, won, rec.cache_info().misses]

    def directed(edge):
        # Five truthful probes under the stated priority retain every pivot
        # through age 3 and the oldest against its selected rival.
        i, j = edge
        b = ratio(mats)
        return [
            y
            for y in range(14)
            if len(set(b[11][y])) == 4
            and all(b[x][y].count(b[x][y][i]) == 1 for x in (1, 2, 4))
            and b[0][y][i] != b[0][y][j]
        ]

    return {
        "order": [solve(4, 11), solve(11, 4)],
        "multiplicity": maximum,
        "directed": [
            [i, j, directed((i, j))] for i in range(4) for j in range(4) if j != i
        ],
    }


def fresh(mats):
    kinds = {}
    regular = []
    for d in (0, 2, 4):
        for letters in product("abAB", repeat=d):
            w = "".join(letters)
            table = [times(m, matrix(w)) for m in mats]
            if not all(tr(t) % 2 and tr(t) % 13 != 2 for t in table):
                continue
            z = [[i for i, v in enumerate(DIRS) if not area(t, v, 13)] for t in table]
            if d <= 2 or w == "AAAA":
                regular.append([w, z])
            for j in range(14):
                c = sum(1 << i for i, v in enumerate(z) if j in v)
                if c and c < 15:
                    kinds.setdefault(min(c, 15 - c), (w, j, c))

    def solve(weight):
        @cache
        def opt(s):
            if sum(v > 0 for v in s) <= 1:
                return 0

            def answer(mask):
                a = tuple(sorted(max(0, v - (mask >> i & 1)) for i, v in enumerate(s)))
                return float("inf") if a == s else opt(a)

            return min(
                (len(w) if weight else 1) + max(answer(q), answer(q ^ 15))
                for q, (w, _, _) in kinds.items()
            )

        return [opt((e + 1,) * 4) for e in range(7)]

    return {
        "regular": regular,
        "binary": sorted(kinds.items()),
        "queries": solve(False),
        "crossings": solve(True),
    }


def run():
    mats = quartet()
    table = records()
    panel = []
    for field in (0, 1):
        active = [
            decision(table, s, lie, field)
            for s, lie in [(0, False), (1, False), (0, True)]
        ]
        direct = [
            fixed(table, changes, delete, field)
            for changes, delete in [(0, 0), (2, 0), (0, 2), (0, 1)]
        ]
        panel.append({"feedback": active, "fixed": direct})
    return {
        "matrices": [[v % 13 for v in m] for m in mats],
        "closures": [greedy(mats, e) for e in (2, 3)],
        "truthful": large_lies(mats),
        "first_failure": four_lies(mats),
        "artin": scan(mats),
        "transport": transported(mats),
        "commutator": commutator(mats),
        "signed": signed(),
        "fresh": fresh(mats),
        "eight": panel,
        "thresholds": set_distances(mats),
    }


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
