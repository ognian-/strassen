"""Paying for a directory turn, and the difference between binding and renewed tags."""

from collections import Counter
from itertools import combinations

from ..fiftyfour._bookupdate import column_masks, union
from ..fiftyfour.bookupdate import (
    Group,
    N,
    best_rows,
    book,
    decode,
    gamma,
    pack,
    pieces,
    receipt,
)
from ..fiftyfour.common import past


def induced(cols):
    graph = {x: {y for y in cols if not cols[x] & cols[y]} for x in cols}
    counts = Counter()

    def descend(path, seen):
        x = path[0]
        y = path[-1]
        for z in graph[y] - seen:
            if z <= x:
                continue
            if len(path) > 1 and z in graph[x]:
                if z > path[1]:
                    counts[len(path) + 1] += 1
            else:
                descend(
                    path + [z], seen | {y} | (set() if len(path) == 1 else graph[y])
                )

    for x in graph:
        descend([x], set())
    return [[k, v] for k, v in sorted(counts.items())]


def witnesses(G):
    large = []
    disjoint = []
    missed = []
    modes = [{}, {}]
    visible = 0
    for g in G:
        visible += (g.hit | g.active).bit_count()
        cols = {
            g.start + k: v
            for k, v in column_masks([g.obligations(z) for z in g.plans]).items()
        }
        if len(g.plans) > 3:
            large.append([g.sites[0], len(cols), induced(cols)])
            assert all(k <= 4 for k, _ in large[-1][-1])
        if cols:
            x, y = next(
                (x, y)
                for x, y in combinations(cols, 2)
                if not cols[x] & cols[y]
                and (g.short >> (x - g.start)) & 1
                and (g.short >> (y - g.start)) & 1
            )
            disjoint.append([x, y])
            if g.start == 257:
                a, b, c = (cols[k] for k in (257, 260, 262))
                assert a & b and b & c and c & a and not a & b & c
                assert not any((g.short | g.long) >> k & 1 for k in (0, 3))
        # Count originally invisible inactive words that become visible under *some* old tie.
        blind = {g.hit & ~g.active & ~union(z): z for z in g.plans}
        if 0 not in blind:
            assert len(blind) in (2, 3) and all(t.bit_count() == 1 for t in blind)
            missed.append(sorted(g.start + t.bit_length() - 1 for t in blind))
        a, b = next((a, b) for a in blind for b in blind if not a & b)
        modes[0][g.sites[0]] = blind[a]
        modes[1][g.sites[0]] = blind[b]
    assert len(disjoint) == 123 and visible == 9165 and len(missed) == 107
    return large, disjoint, missed, modes


def odd(wires, split):
    """Build service pairs from disjoint 12-bit columns, with one retained selector."""
    m = len(wires)
    if split:
        # Distinct installations on sender A and B. Reuse group 0 of A as a star.
        rows = [[wires[0][0], 0]]
        for j in range(m):
            rows.extend(
                [
                    [wires[j][int(j == 0)], wires[j][0]],
                    [wires[(j + 1) % m][1], wires[j][1]],
                ]
            )
    else:
        rows = [[wires[j][1], wires[(j + 1) % m][0]] for j in range(m)]
    ids = {x: (j, b) for j, p in enumerate(wires) for b, x in enumerate(p)}
    assert len(set(ids)) == 2 * m

    def obligations(pair):
        return {
            (s if split else 0, ids[x][0]): ids[x][1] for s, x in enumerate(pair) if x
        }

    tasks = list(map(obligations, rows))
    assert all(len(t) == 2 or i == 0 and split for i, t in enumerate(tasks))
    n = len(rows)
    for i, t in enumerate(tasks):
        conflict = {
            j
            for j, u in enumerate(tasks)
            if any(u.get(a, v) != v for a, v in t.items())
        }
        assert conflict == {(i - 1) % n, (i + 1) % n}
    # Dropping any one row makes an alternating assignment possible.
    for j in range(n):
        tables = [{}, {}]
        for i in range(1, n):
            q = tables[i % 2]
            for a, v in tasks[(j + i) % n].items():
                assert q.setdefault(a, v) == v
    return [n, rows[:4], rows[-2:]]


def parity(blind):
    """One retained book under a fixed two-tag interface."""
    n = len(blind)
    rows = []
    for j in range(n):
        for b in (0, 1):
            rows.append([blind[j][b], blind[(j + 1) % n][b ^ (j < n - 1)]])
    triples = [j for j, t in enumerate(blind) if len(t) == 3]
    rows.extend([[blind[j][2], blind[j][2]] for j in triples])
    # Exactly the omitted row must fail under this physical assignment.
    for i, r in enumerate(rows):
        if i < 2 * n:
            j, b = divmod(i, 2)
            v = [b if k <= j else 1 - b for k in range(n)]
        else:
            j = triples[i - 2 * n]
            v = [0 if k < j else 1 for k in range(n)]
            v[j] = 2
        missed = {t[a] for t, a in zip(blind, v, strict=True)}
        assert [p for p in rows if missed.issuperset(p)] == [r]
    return [len(rows), rows[:4], rows[-3:]]


def stream(G, modes, x):
    codes = [receipt(G, p) for p in modes]
    lookup = [best_rows(c) for c in codes]

    def emit(m, y):
        costs, winner = lookup[m]
        if costs[y] == 17:
            return "0" + format(y, "016b")
        k = min(winner[y], key=lambda t: (abs(t - y), t))
        return "1" + codes[m][k] + gamma(y - k)

    old = "".join(emit(0, k) for k in range(N))
    assert len(old) == 1098845
    raw = pack(old)
    assert decode(raw, N, codes[0]) == b"".join(k.to_bytes(2) for k in range(N))
    # Mode 1 sees x, mode 0 misses. Compare first arrival 0 and second x.
    assert lookup[0][0][x] == 17 and lookup[1][0][x] == 16
    end = len(old) // 8
    results = []
    for m in ((0, 0), (0, 1), (1, 1)):
        for held in (False, True) if m[0] == m[1] else (False,):
            frame = raw
            n = len(old)
            records = []
            for j, (k, y) in enumerate(zip(m, (0, x), strict=True)):
                send = not held or not j
                body = emit(k, y)
                add = (str(k) if send else "") + body
                q, t = divmod(n, 8)
                rest = format(frame[q], "08b")[:t] if t else ""
                frame = frame[:q] + pack(rest + add)
                data = "".join(format(v, "08b") for v in frame[end:])
                part = data[n - 8 * end : n - 8 * end + len(add)]
                tag = int(part[0]) if send else m[0]
                assert tag == k and decode(
                    pack(part[int(send) :]), 1, codes[tag]
                ) == y.to_bytes(2)
                n += len(add)
                records.append([add, n, len(frame), frame[end:].hex()])
            results.append([list(m), held, records])
    return results


def run(times, inputs):
    A = [x for x, _ in book() if x < N]
    G = [Group.make(g) for g in pieces(A)]
    large, wires, blind, modes = witnesses(G)
    assert sum(len(t) == 3 for t in blind) == 3
    g = next(g for g in G if g.start == 193)
    x = g.start + (g.hit & ~g.active & ~union(modes[0][g.sites[0]])).bit_length() - 1
    zero = next(
        v for (a, b), v in past(55, "doublebook")["joint_gain"] if (a, b) == (0, 0)
    )
    u = N - 9165
    assert u * u == zero
    return {
        "large": large,
        "disjoint": wires,
        "odd": [odd(wires, t) for t in (False, True)],
        "four": [[t, wires[0][0]] for t in (257, 260, 262)] + [[0, wires[0][1]]],
        "blind": blind,
        "parity": parity(blind),
        "byte_losses": (u + 107) ** 2 - u * u,
        "second": x,
        "streams": stream(G, modes, x),
    }
