"""Private requests at a horizontal/vertical turn and the same physical stock."""

from itertools import product

from ._write import emit

C = range(8)


def ok(t):
    a, b, c = sorted(t)
    return max(b - a, c - b, a + 8 - c) <= 3


T = [t for t in product(C, repeat=3) if ok(t)]
ORIENT = [int((b - a) % 8 <= 3) for a, b, _ in T]


def private():
    def unique(u, v, x, y):
        return [
            i
            for i in range(-4, 4)
            if (u + i - x + 1) % 8 <= 2 and (v + 3 * i - y + 1) % 8 <= 2
        ]

    out = []
    for a, b in product((-1, 1), repeat=2):
        pairs = []
        for x, y in product((-1, 0, 1), repeat=2):
            h, v = unique(a, 0, x, y), unique(0, b, x, y)
            if len(h) == len(v) == 1 and unique(0, 0, x, y) == [0]:
                pairs.append((h[0], v[0]))
        assert (-3 * a, 0) in pairs and (0, -b) in pairs
        out.append([a, b, pairs])
    return out


def domains(k):
    def mask(t, r):
        j = 0 if abs(r) == 1 else 2
        m = 0
        for i, u in enumerate(T):
            a, b = (u, t) if r > 0 else (t, u)
            if ok([a[h] if h == j else b[h] for h in range(3)]):
                m |= 1 << i
        return m

    around = [1, k, -k, -1]
    M = [[mask(t, r) for r in around] for t in T]
    count = spread = sharp = 0
    widths = [
        min(max((a - b) % 8 for a in C if (m >> a) & 1) for b in C)
        for m in range(1, 256)
    ]

    def walk(v, choices):
        nonlocal count, spread, sharp
        n = len(v)
        if n == 4:
            pool = [[j for j in range(48) if (m >> j) & 1] for m in choices]
            for odd in product(*pool):
                idx = v + list(odd)
                assert len({ORIENT[t] for t in idx}) == 1
                width = min(
                    widths[sum(1 << p for p in {T[t][j] for t in idx}) - 1]
                    for j in (0, 2)
                )
                spread = max(spread, width)
                count += 1
                if all((T[t][1] - T[t][0]) % 8 == (T[t][2] - T[t][1]) % 8 for t in idx):
                    assert len(set(idx)) == 1
                    sharp += 1
            return
        a, b, c, d = choices[n:] + choices[:n]
        for j, (p, q, r, s) in enumerate(M):
            if not n and T[j][1]:
                continue
            if a & p and b & q and c & r and d & s:
                u = [a & p, b & q, c & r, d & s]
                walk(v + [j], u[4 - n :] + u[: 4 - n])

    walk([], [(1 << 48) - 1] * 4)
    return {"local": count, "max_width": spread, "all_threes": sharp}


def legal(i, t, m, signed):
    raw = sum((-w if min(i, t) <= j < max(i, t) else w) for j, w in enumerate(m))
    return 4 * (raw if signed else abs(raw)) >= 3 * sum(m)


def unchanged():
    offsets = (0, 3, 4, 1, 0, 3, 4, 1)
    stock = [
        (x, (3 * x + offsets[z]) % 8, z, 3 * z % 8, t)
        for x, z, t in product(C, C, (1, 4, 7))
    ]
    out = []
    for m, signed in [
        ([1] * 8, False),
        ([1, 3] * 4, False),
        ([1] * 8, True),
        ([1, 3] * 4, True),
    ]:
        n = 8 + signed
        q = [[t for t in range(n) if legal(i, t, m, signed)] for i in C]
        done = set()
        for row in stock:
            done.update(product(*(q[i] for i in row)))
        out.append([m[1], signed, len(done), n**5])
    return out


def run():
    assert len(T) == 48
    return {
        "probes": private(),
        "local": {k: domains(k) for k in (3, -3)},
        "stock": unchanged(),
    }


if __name__ == "__main__":
    emit(run)
