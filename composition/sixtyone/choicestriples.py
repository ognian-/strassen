"""Exact rank certificates for rotation prices under every triple of four."""

from random import Random

from ..sixty.choicesbase import emit

Q = 1000000007
p = 101


def basis(cols):
    piv = {}
    for i, col in enumerate(cols):
        v = list(col)
        for j, u in enumerate(v):
            if u % p:
                if j in piv:
                    v[j:] = [(z - u * w) % p for z, w in zip(v[j:], piv[j])]
                else:
                    piv[j] = [z * pow(u, -1, p) % p for z in v[j:]]
                    break
    return len(piv)


def step(x, a):
    groups = {}
    for i, t in enumerate(x):
        rate = 1 + (i % 3 == 0)
        z = t + rate * a
        assert z % Q
        r, slots = groups.setdefault(z // Q, [0, []])
        groups[z // Q][0] += z % Q
        slots.append(i)
    y = []
    prev = [-1] * len(x)
    for k, (w, slots) in sorted(groups.items()):
        assert w % Q
        c, r = divmod(w, Q)
        prefix = len(slots) - 1 - c
        for i in slots:
            prev[i] = len(y) + prefix
        y.extend([k * Q] * prefix + [k * Q + r] + [k * Q + Q] * c)
    return y, prev


def jac(maps):
    n = len(maps[0])
    labels = list(range(n))
    used = set()
    for order in reversed(maps):
        labels = [labels[k] for k in order]
        col = [0] * n
        for i, x in enumerate(labels):
            col[x] += 1 + (i % 3 == 0)
        key = tuple(col)
        if key not in used:
            yield key
        used.add(key)
        if len(set(labels)) == 1:
            break


def run():
    words = [
        (64, 31),
        (12, 229),
        (12, 175),
        (64, 1658),
        (24, 2899),
        (24, 1657),
        (192, 13329),
        (64, 6358),
        (64, 6259),
        (192, 32441),
    ]
    rows = []
    for q, (d, length) in enumerate(words, 1):
        rand = Random(6147)
        x = [0] * (3 * q)
        table = []
        total = 0
        for _ in range(length):
            a = rand.randrange(Q // d, 3 * Q // d)
            total += a
            x, prev = step(x, a)
            table.append(prev)
        after, final = step(x, 1)
        cols = list(jac(table))
        assert final == list(range(3 * q)) or [
            final[i] for i, v in enumerate(x) if v % Q
        ] == [i for i, v in enumerate(x) if v % Q]
        assert basis(cols) == 3 * q - 2 * q // 3
        assert sum(x) == 4 * q * total
        rows.append([q, d, length, total, x, after, basis(cols), cols])
    return {"seed": 6147, "Q": Q, "rows": rows}


if __name__ == "__main__":
    emit(run)
