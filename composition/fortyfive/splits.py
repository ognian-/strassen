"""One split, one exchange involving a new summand, one immediate merge."""

from collections import Counter

from ..twentyeight.double import exchange, freeze, tensor
from .common import get


def merge(x, y, k):
    z = list(x)
    z[k] ^= y[k]
    return tuple(z)


def moves(s, v):
    # Split the first factor. The complementary part can be chosen first
    # instead, so it suffices to exchange the named first part.
    for j, (a, b, c) in enumerate(s):
        for h, (p, q, r) in enumerate(s):
            if j == h:
                continue
            for u in range(1, 512) if b == q or c == r else [p]:
                if u == a or u & (v & -v):
                    continue
                for _, two in exchange([(u, b, c), (p, q, r)]):
                    yield j, h, [(a ^ u, b, c), *map(tuple, two)]


def compress(s, j, h, new):
    old = [t for k, t in enumerate(s) if k not in (j, h)]
    for b in range(3):
        for a in range(b + 1, 15):
            x = new[b]
            y = (new + old)[a]
            diff = [i for i in range(3) if x[i] != y[i]]
            if len(diff) > 1:
                continue
            z = [t for i, t in enumerate(new + old) if i not in (b, a)]
            if diff:
                z.append(merge(x, y, diff[0]))
            yield freeze(z)


def run(times, inputs):
    i, a, v, move, (_, _, terms) = next(r for r in get("lift") if r[0] == 24)
    assert a == 0
    q = freeze([(x ^ v if x & (v & -v) else x, y, z) for x, y, z in terms[:-1]])
    component = [q]
    seen = {q}
    for s in component:
        for _, r in exchange(s):
            t = freeze(r)
            if t not in seen:
                component.append(t)
                seen.add(t)
    assert len(seen) == 64
    target = tensor(q)

    def outer(b, c):
        return sum(c << (9 * i) for i in range(9) if b >> i & 1)

    M = 0
    for x, y, z in terms:
        if x & (v & -v):
            M ^= outer(y, z)
    rows = Counter()
    new = set()
    for state in component:
        for axis in range(3):
            s = [t[axis:] + t[:axis] for t in state]
            for j, h, parts in moves(s, v if axis == 0 else 0):
                rows["exchanges"] += 1
                for w in compress(s, j, h, parts):
                    w = freeze([t[-axis:] + t[:-axis] for t in w])
                    rows["merges"] += 1
                    rows[f"axis{axis}"] += 1
                    if w in seen or w in new:
                        continue
                    new.add(w)
                    assert len(w) == 14 and tensor(w) == target
                    piv = {}

                    def reduce(z):
                        while z and z.bit_length() in piv:
                            z ^= piv[z.bit_length()]
                        return z

                    for _, b, c in w:
                        r = reduce(outer(b, c))
                        if r:
                            piv[r.bit_length()] = r
                    rows["zero"] += not reduce(M)
                    rows["old_coordinate"] += all(
                        not (b & 1 and c & 8) for _, b, c in w
                    )
    return dict(counts=dict(rows), new=len(new), first=min(new, default=None))
