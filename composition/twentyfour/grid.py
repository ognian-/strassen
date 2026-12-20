"""Boundary-labelled square contractions with a dihedrally invariant perturbation."""

from collections import Counter
from itertools import combinations, product

from ..eto_pilot import cut_price, reduce_rows


def cell(ports, dirty):
    n, e, s, w = ports
    return int(n == s and e == w) + 2 * int(dirty and n != s and e != w)


def direct(mask):
    result = []
    for b in product(range(2), repeat=8):
        s = 0
        for x, y, z, t in product(range(2), repeat=4):
            ports = [
                (b[0], x, t, b[7]),
                (b[1], b[2], y, x),
                (y, b[3], b[4], z),
                (t, z, b[5], b[6]),
            ]
            v = 1
            for i, p in enumerate(ports):
                v *= cell(p, mask >> i & 1)
            s += v
        # Independently sum the actual paths: each selected site flips
        # its row and column bit, with weight two per flip.
        u = 0
        for h in range(16):
            if h & ~mask:
                continue
            checks = [
                (b[i] ^ b[j]) == ((h & k).bit_count() % 2)
                for i, j, k in [(0, 5, 9), (1, 4, 6), (2, 7, 3), (3, 6, 12)]
            ]
            if all(checks):
                u += 2 ** h.bit_count()
        assert s == u
        result.append(s)
    return result


def permute(v, n, f):
    return sum(((v >> (n - 1 - i)) & 1) << (n - 1 - f(i)) for i in range(n))


def run(times, inputs):
    panel = {m: direct(m) for m in range(16) if m.bit_count() == 2}
    rows = []
    for m, t in panel.items():
        actions = []
        for r, flip in product(range(4), range(2)):

            def image(i, n):
                return ((n - 1 - i if flip else i) + r * (n // 4)) % n

            h = sum(
                1 << (((-i if flip else i) + r) % 4) for i in range(4) if m >> i & 1
            )
            step = [image(i, 8) for i in range(8)]
            assert all(
                t[x] == panel[h][permute(x, 8, step.__getitem__)] for x in range(256)
            )
            actions.append([h, step])
        ranks = []
        for offset in range(4):
            v = [t[permute(x, 8, lambda i: (i + offset) % 8)] for x in range(256)]
            ranks.append(len(reduce_rows([v[i : i + 16] for i in range(0, 256, 16)])))
        rows.append(
            dict(
                mask=m,
                sites=[i for i in range(4) if m >> i & 1],
                values=t,
                actions=actions,
                ranks=ranks,
                hist=Counter(t),
            )
        )
    edges = []
    for (m, t), (n, u) in combinations(panel.items(), 2):
        bad = [i for i in range(256) if t[i] != u[i]]
        edges.append([m, n, len(bad), [bad[0], t[bad[0]], u[bad[0]]] if bad else []])
    return dict(rows=rows, edges=edges, direct_sum=cut_price())
