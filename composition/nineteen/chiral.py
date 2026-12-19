"""Finite coefficient comparison with repeated labels and reordered contractions."""

from collections import Counter
from functools import reduce
from itertools import combinations, permutations, product
from operator import mul

from .. import chiral_pilot as ch


def symbol(t, word):
    k = ch.comb_pair(t)
    if k is None or word[k] == word[k + 1]:
        return None
    d = sum(1 << j for j in set(word))
    i, j = word[k : k + 2]
    return (d, j, i) if k % 2 else (d, i, j)


def control():
    # A Walsh coefficient is represented by a signed matrix unit and
    # a character mask. Brackets act by the matrix-unit rules.
    def bracket(v, w):
        z = Counter()
        for (i, j, a), x in v.items():
            for (k, col, b), y in w.items():
                if j == k:
                    z[i, col, a ^ b] += x * y
                if col == i:
                    z[k, j, a ^ b] -= x * y
        return {k: x for k, x in z.items() if x}

    def pair(values, i):
        return [*values[:i], bracket(values[i], values[i + 1]), *values[i + 2 :]]

    checks = tight = overlap = 0
    for word in permutations(range(5)):
        v = [{(i, i + 1, 1 << i): 1} for i in word]
        for i, j in combinations(range(4), 2):
            if i + 1 == j:
                a, b, c = v[i : i + 3]
                parts = [bracket(bracket(x, y), z) for x, y, z in [(a, b, c), (b, c, a), (c, a, b)]]
                if any(sum(h.get(k, 0) for h in parts) for k in set().union(*parts)):
                    raise ArithmeticError("Jacobi")
                overlap += 1
                continue
            left = pair(pair(v, i), j - 1)
            if left != pair(pair(v, j), i):
                raise ArithmeticError("disjoint")
            checks += 1
            tight += all(left)
    return dict(disjoint=checks, both_nonzero=tight, jacobi=overlap)


def run(times, inputs):
    # All records after forgetting failures on consumers. An empty
    # consumer set has identically zero readout and is omitted.
    records = [(t, u) for t in range(16) for u in range(1, 16) if not u & ~t]
    matrices = [[ch.matrix(t, u, i) for i in range(4)] for t, u in records]
    # Give each record a fixed price equal to the numeric consumer mask.
    charges = [u for t, u in records]
    decoder = {}
    by_sum = {}
    data = []
    for d in range(2, 6):
        signed = Counter()
        totals = Counter()
        controls = 0
        for word in product(range(4), repeat=d):
            for mask in range(16):
                value = reduce(mul, (1 - (mask >> i & 1) for i in word), 1)
                if value != int(not any(mask >> i & 1 for i in set(word))):
                    raise ArithmeticError("commutative")
                controls += 1
            for t in ch.planar(0, d):
                key = symbol(t, word)
                if key is not None:
                    support, i, j = key
                # Pointwise before summation. Keep an independent readout
                # for each exact support as well as one aggregate.
                vector = []
                sectors = [0] * 16
                for (s, u), a, c in zip(records, matrices, charges, strict=True):
                    value = ch.evaluate(t, [a[i] for i in word])[1]
                    expected = 0 if key is None or support & ~s else (u >> i & 1) - (u >> j & 1)
                    if value != expected:
                        raise ArithmeticError("residue")
                    vector.append(value)
                    sectors[s] += c * value
                vector = tuple(vector)
                if decoder.setdefault(vector, key) != key:
                    raise ArithmeticError("code collision")
                if by_sum.setdefault(key, tuple(sectors)) != tuple(sectors):
                    raise ArithmeticError("support")
                signed[key] += 1
                totals[sum(sectors)] += 1
        data.append(
            dict(
                slots=d,
                trees=sum(signed.values()),
                vanished=signed[None],
                controls=controls,
                symbols=len(signed),
                sums=len(totals),
            )
        )
    if len(decoder) != 49:
        raise ArithmeticError("alphabet")
    # Compare insertion sites of the same ordered two-slot component.
    # A nonzero inner pair must occupy the deepest outer slot.
    grafts = Counter()
    for outer in ch.planar(0, 4):
        for slot in range(4):
            t = ch.graft(outer, slot, (slot, slot + 1), 2)
            for word in product(range(4), repeat=5):
                k = ch.comb_pair(outer)
                status = (
                    "off"
                    if k is None or slot not in (k, k + 1)
                    else "repeat"
                    if word[slot] == word[slot + 1]
                    else "live"
                )
                if (symbol(t, word) is None) != (status != "live"):
                    raise ArithmeticError("slot")
                grafts[status] += 1
    # Symmetric charges erase even the support readouts.
    for vec in decoder:
        pieces = Counter()
        for v, (t, u) in zip(vec, records, strict=True):
            pieces[t] += v * u.bit_count()
        if any(pieces.values()):
            raise ArithmeticError("symmetric")
    # Check the cofactor action on the oriented Koszul generator.
    cofactor = 0
    for a, b, c, d in product(range(-1, 2), repeat=4):
        for u, v in product(range(-2, 3), repeat=2):
            h = (a * u + b * v, c * u + d * v, 0)
            if [ch.bracket(h, e)[1] for e in ((1, 0, 0), (0, 1, 0))] != [
                -d * v - c * u,
                b * v + a * u,
            ]:
                raise ArithmeticError("cofactor")
            cofactor += 1

    g, roots, _ = ch.j.p.graph()
    _, work, _ = ch.j.t.compile_batch(g, roots, [ch.j.p.point(0, 0, 5)])
    trade = ch.trade(work)
    return dict(
        grafts=grafts,
        cofactor=cofactor,
        records=len(records),
        statistics=data,
        alphabet=len(decoder),
        support_vectors=len(set(by_sum.values())),
        bits=(len(decoder) - 1).bit_length(),
        interchange=control(),
        trade=trade,
    )
