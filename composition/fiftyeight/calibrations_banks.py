"""Peak and summed prices with joint bank identity at every release fraction."""

from functools import cache
from itertools import product

from ..fiftythree.overlaps import edit
from ..fiftytwo.protocols import codes
from ..fortyseven.common import past


def front(rows):
    out = []
    cap = 10**30
    for a, b in sorted(rows):
        if b < cap:
            out.append((a, b))
            cap = b
    return tuple(out)


def prune(rows):
    out = []
    for v in sorted(set(rows)):
        if not any(all(a <= b for a, b in zip(u, v, strict=True)) for u in out):
            out.append(v)
    return out


class Profiles:
    def __init__(self):
        self.nodes = []
        self.ids = {}

    def add(self, N, stop, branches):
        key = N, stop, branches
        if key not in self.ids:
            self.ids[key] = len(self.nodes)
            self.nodes.append(key)
        return self.ids[key]

    def identify(self, H, P, E, bank, stop, d, pad):
        @cache
        def state(x, y, k):
            legal = all((x | y) & e != e for e in E)
            N = x.bit_count() * (2 * (k + pad) + 1) + y.bit_count()
            if not k or not N:
                return self.add(N, False, ()) if legal else -1
            children = []
            for j, p in enumerate(P):
                if bank >> j & 1:
                    b = tuple(
                        state(x & m, (y & m) | (x & ~m), k - 1) for m in (~p, p, 0)
                    )
                    if -1 not in b:
                        children.append((j, b))
            if not children and not (stop and legal):
                return -1
            return self.add(N, stop and legal, tuple(children))

        v = state(H, 0, d)
        state.cache_clear()
        return v

    def fees(self, A, B):
        table = []
        out = []
        for N, stop, branches in self.nodes:
            if not branches and not stop:
                table.append(((0, 0),))
                out.append(())
                continue
            opts = []
            if stop:
                opts.append((A[-1], N * A[-1]))
            by = []
            if not stop or A[-1] > min(A) + min(B):
                for i, (l, m, r) in branches:
                    bills = []
                    a, b, c = A[i] + B[0], A[i] + B[1], A[i] + B[2]
                    u, v, w = self.nodes[l][0], self.nodes[m][0], self.nodes[r][0]
                    const = u * a + v * b + w * c
                    for (x, p), (y, q), (z, s) in product(table[l], table[m], table[r]):
                        bills.append(
                            (
                                max(
                                    (a + x) if u else 0,
                                    (b + y) if v else 0,
                                    (c + z) if w else 0,
                                ),
                                p + q + s + const,
                            )
                        )
                    opts.extend(bills)
                    by.extend((i, h, t) for h, t in front(bills))
            table.append(front(opts))
            out.append(by)
        return out


def pairs(data):
    cases = past(53, "overlaps")["cases"]
    for stop in [0, 1]:
        G = Profiles()
        inputs = {}
        cand = {}
        for i, (k, u, v, f, d, pad, *_) in enumerate(data):
            if f != stop:
                continue
            h, r, w, _, E, _ = cases[k]
            U = tuple(
                G.identify(h | 32, edit(r, w), E, b, stop, d, pad) for b in (u, v)
            )
            assert -1 not in U
            inputs[i] = U
            cand[U] = set()
        for A, B in product(codes(3 + stop), codes(3)):
            f = G.fees(A, B)
            for U, bucket in cand.items():
                p, q = U
                joint = [
                    (x, y, r + s, i == j)
                    for (i, x, r), (j, y, s) in product(f[p], f[q])
                ]
                early = prune((x, y, c) for x, y, c, b in joint)
                late = prune((x, y, c) for x, y, c, b in joint if b)
                for x, y, c in late:
                    for e, g, k in early:
                        bucket.add((x, y, e, g, c, k))
        store = {U: prune(V) for U, V in cand.items()}
        for i, U in inputs.items():
            yield i, store[U]


def price(records, h, j, naive=False):
    a = h - j
    return front(
        (
            (
                j * max(x, y) + a * max(e, g)
                if naive
                else max(j * x + a * e, j * y + a * g)
            ),
            j * c + a * k,
        )
        for x, y, e, g, c, k in records
    )


def run(times, inputs):
    data = past(55, "latebank")["fronts"]
    certified = {}
    changes = []
    for i, rec in pairs(data):
        assert price(rec, 1, 1) == tuple(map(tuple, data[i][-1]))
        assert price(rec, 1, 0) == tuple(map(tuple, data[i][-2]))
        certified[i] = rec
        trial = next(
            (
                [h, j, price(rec, h, j), price(rec, h, j, True)]
                for h in range(2, 10)
                for j in range(1, h)
                if price(rec, h, j) != price(rec, h, j, True)
            ),
            None,
        )
        if trial:
            changes.append([i, trial])
    return {
        "laws": [certified[i] for i in range(len(data))],
        "changes": sorted(changes),
    }
