"""Follow the forced physical partition across overlapping saturated menus."""

from collections import Counter, defaultdict
from itertools import combinations

from ..fiftysix.threebanks import worlds
from ..fortyseven.common import get
from .bankfour import bits, catalog, examine, mask

REQUIRES = ("weightcuts",)


def groups(q, I):
    # The window 9..24 must contribute exactly four. Each one-step
    # exchange to the right forces equal membership at distance sixteen.
    V = (1 << 32) - (1 << q)
    full = [v for v in I if (v & V).bit_count() == 16]
    assert len(full) == (8 if q >= 8 else 9)
    A = []
    for S in combinations(range(9, 25), 4):
        m = mask(S)
        x = m | ((m & 65024) << 16)
        for t in range(1 << (9 - q)):
            y = x | (t << q)
            if all((y & v).bit_count() == 4 for v in full) and all(
                (y & v).bit_count() <= 4 for v in I
            ):
                A.append(y)
    return V, sorted(A)


def partitions(V, B):
    P = defaultdict(list)
    for i, x in enumerate(B):
        for y in B[i + 1 :]:
            if not (x & y):
                P[x | y].append((x, y))
    return [
        (a, b, c, d)
        for u in P
        if (V ^ u) in P
        for a, b in P[u]
        for c, d in P[V ^ u]
        if b < c
    ]


def support():
    labels, ok, _ = catalog("tight")
    out = Counter()
    for z in ok:
        if z.bit_count() != 4:
            continue
        row = [labels[i] for i in bits(z)]
        small = [x for x in row if x.bit_count() == 2]
        assert len(small) <= 2
        if len(small) == 2:
            assert not small[0] & small[1]
        assert all(a | b | c == 31 for a, b, c in combinations(row, 3))
        out[len(small)] += 1
    return dict(sorted(out.items()))


def run(times, inputs):
    T = sorted(set(worlds()[1]), key=lambda t: (-len(t), t))
    k = T.index(tuple(range(9, 25)))
    I = [mask(T[i]) for i in (k, *(j for j in range(len(T)) if j != k))]
    G = {q: groups(q, I) for q in range(9, 4, -1)}
    A = sorted(set().union(*(set(X) for V, X in G.values())))
    data = examine(I, A)
    hits = {}
    steps = []
    new = mask(T[1])
    assert new == mask([4, 5, 6, 12, 13, 14, 15, 21, 22, 23, 24, 25, 26, 27, 28, 29])
    profiles = Counter()
    for q, (V, X) in G.items():
        valid = [x for x in X if data[x]["tight"] != "-"]
        W = partitions(V, valid)
        if q < 9:
            sub = G[q + 1][0]
            prev = set(hits[q + 1])
            assert all(tuple(sorted(t & sub for t in Q)) in prev for Q in W)
        if q == 7:
            for P in W:
                profile = tuple(sorted((new & x).bit_count() for x in P))
                assert profile[1] >= 3
                profiles[profile] += 1
        hits[q] = W
        steps.append([q, len(X), len(valid), len(W)])
    [P] = hits[5]
    sizes = [(new & x).bit_count() for x in P]
    assert sorted(sizes) == [3, 4, 4, 4]
    final = P[sizes.index(3)] | (1 << 4)
    line = next(
        v for v in get("weightcuts", inputs)["short"] if v["bank"] == list(bits(final))
    )
    assert line["smaller"] == [[4, 9, 11]]
    triple = next(t for t in T if sorted(set(t) & set(bits(final))) == [4, 9, 11])
    assert all(any(mask(t) & final == mask(b) for t in T) for b in line["bases"])
    return {
        "profiles": [[*a, z] for a, z in sorted(profiles.items())],
        "shapes": support(),
        "steps": steps,
        "at_seven": [[list(bits(x)) for x in v] for v in hits[7]],
        "last": [list(bits(x)) for x in P],
        "usage": sizes,
        "enter": list(bits(new)),
        "blocked": line,
        "last_list": triple,
    }
