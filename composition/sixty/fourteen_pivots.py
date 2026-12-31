"""One fixed board and an eleven-coordinate partition. Only two leaves change."""

from collections import Counter
from math import comb

from .fourteen_faces import Generator, syndrome

FULL = (1 << 11) - 1
NEED = 3**12 - (1 << 19)


def covers(mask, value):
    u = mask
    while True:
        yield u, value & u
        if not u:
            break
        u = (u - 1) & mask


def split(n):
    def w(m):
        d = m.bit_length()
        return sum(
            min(comb(m, k) << (m - k), comb(m - d, k - d) << m) for k in range(d, m + 1)
        )

    return [[j, w(j), w(n - j), w(j) * w(n - j)] for j in range(1, n // 2 + 1)]


def initial():
    return list(Generator(1).tree(7, axes=FULL))


def validate(faces):
    C = [v for v in range(1 << 12) if v.bit_count() % 2 and not syndrome(v)]
    assert len(C) == 128
    # Delete one parity position in 12 bits. Each ball now has size 12.
    X = [v & FULL for v in C]
    table = {}
    reserve = []
    for y, (m, t) in zip(X, faces, strict=True):
        points = [x for x in range(FULL + 1) if x & m == t]
        ball = [y] + [y ^ (1 << j) for j in range(11)]
        assert len(points) == 16
        reserve.extend(points[12:])
        for a, b in zip(ball, points[:12], strict=True):
            assert a not in table
            table[a] = b
    rest = sorted(set(range(FULL + 1)) - set(table))
    table.update(zip(rest, reserve, strict=True))
    assert len(set(table.values())) == FULL + 1
    for y, (m, t) in zip(X, faces, strict=True):
        sample = [table[y]] + [table[y ^ (1 << j)] for j in range(11)]
        a, b = FULL, 0
        for x in sample:
            a &= x
            b |= x
        assert (FULL ^ (b ^ a), a) == (m, t)
    return X


def run():
    data = initial()
    centres = validate(data)
    F = Counter(w for m, t in data for w in covers(m, t))
    start = total = len(F)
    steps = []
    changes = []
    for _ in range(8):
        was = total
        for i in range(len(data)):
            m, x = data[i]
            for j in range(i + 1, len(data)):
                M, y = data[j]
                d = x ^ y
                if m != M or d.bit_count() != 1:
                    continue
                old = [w for t in (x, y) for w in covers(m, t) if w[0] & d]
                loss = sum(F[w] == 1 for w in old)
                for k in range(11):
                    f = 1 << k
                    if f & m:
                        continue
                    new = [
                        w for t in (x, x | f) for w in covers(m ^ d ^ f, t) if w[0] & f
                    ]
                    gain = sum(not F[w] for w in new)
                    if gain > loss:
                        if total >= NEED and total - loss < NEED:
                            changes.append(len(steps))
                        total += gain - loss
                        steps.append([i, j, k, loss, gain, total])
                        m = m ^ d ^ f
                        x &= m
                        data[i] = m, x
                        data[j] = m, x | f
                        F.subtract(old)
                        F.update(new)
                        break
        if was == total:
            break
    assert len({w for m, t in data for w in covers(m, t)}) == total
    assert validate(data) == centres
    cross = next(i for i, row in enumerate(steps) if row[-1] >= NEED)
    assert max(x[3] for x in split(7)) < 3**7 - 2**11
    assert max(x[3] for x in split(14)) < 3**14 - 2**22
    return {
        "split": [split(n) for n in (7, 12, 14)],
        "count": len(centres),
        "start": start,
        "end": total,
        "steps": steps,
        "cross": cross,
        "common_losses": changes,
    }


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    arg = cmd.parse_args().out
    arg.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
