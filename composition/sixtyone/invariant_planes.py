"""Marked planes, excess directions, and a trace pairing on a transverse slice."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb

from ._write import emit

P = 29
ROOTS = tuple(x for x in range(P) if pow(x, 7, P) == P - 1)


def matchings(indices, planar=False):
    if not indices:
        yield ()
        return
    a = indices[0]
    for j in range(1, len(indices), 2 if planar else 1):
        left = indices[1:j]
        right = indices[j + 1 :]
        pair = ((a, indices[j]),)
        if planar:
            for lpart, rpart in product(matchings(left, True), matchings(right, True)):
                yield pair + lpart + rpart
        else:
            for rest in matchings(left + right):
                yield pair + rest


def packets():
    chars = [v for v in product(range(1, 7), repeat=6) if sum(v) % 7 == 0]
    middle = [v for v in chars if sum(v) == 21]
    rational = {
        v for v in middle if all(sum(a * x % 7 for x in v) == 21 for a in range(1, 7))
    }
    packets = []
    exceptional = (19, 7, 13, 10, 28, 22)
    for pairs in matchings(tuple(range(6))):
        assert any(exceptional[i] + exceptional[j] != 33 for i, j in pairs)
        for t in product(range(1, 7), repeat=3):
            v = [0] * 6
            for (i, j), x in zip(pairs, t, strict=True):
                v[i] = x
                v[j] = 7 - x
            packets.append(tuple(v))
    assert set(packets) == rational
    return {
        "primitive": len(chars),
        "middle": len(middle),
        "rational": len(rational),
        "orbits": len(rational) // 6,
        "slots": len(packets),
        "multiplicities": {
            str(k): v for k, v in Counter(Counter(packets).values()).items()
        },
    }


def rank(rows, prime):
    basis = {}
    for raw in rows:
        row = [x % prime for x in raw]
        for j in range(len(row)):
            value = row[j]
            if not value:
                continue
            if j not in basis:
                basis[j] = [(x * pow(value, -1, prime)) % prime for x in row]
                break
            row = [(x - value * y) % prime for x, y in zip(row, basis[j], strict=True)]
    return len(basis)


def trace_word(word):
    total = 0
    for start in range(8):
        mask = start
        sign = (-1) ** mask.bit_count()
        for letter in reversed(word):
            bit = 1 << (letter // 2)
            if bool(mask & bit) == bool(letter % 2):
                break
            sign *= (-1) ** (mask & (bit - 1)).bit_count()
            mask ^= bit
        else:
            if mask == start:
                total += sign
    return total


def exterior_signs():
    count = 0
    for word in permutations(range(6)):
        inversions = sum(a > b for a, b in combinations(word, 2))
        assert trace_word(word) == (-1) ** inversions
        count += 1
    assert trace_word((0, 1, 0, 1, 4, 5)) == 0
    return count


def factors(roots):
    # Binary forms in z,w as coefficient lists indexed by power of z.
    result = [1]
    for r in roots:
        result = multiply(result, [-r, 1])
    return result


def multiply(x, y):
    out = [0] * (len(x) + len(y) - 1)
    for i, u in enumerate(x):
        for j, v in enumerate(y):
            out[i + j] = (out[i + j] + u * v) % P
    return out


def evaluate(x, r):
    return sum(c * pow(r, i, P) for i, c in enumerate(x)) % P


def jacobian(x, y):
    out = [0] * (len(x) + len(y) - 3)
    for i, u in enumerate(x):
        for j, v in enumerate(y):
            k = i + j - 1
            if 0 <= k < len(out):
                out[k] += (i * (len(y) - 1) - j * (len(x) - 1)) * u * v
    return [t % P for t in out]


def last_reading(binary, r):
    # Reduce at pole 4 to pole 3, then evaluate the last factor of the plane period.
    total = 0
    for j, c in enumerate(binary):
        if j >= 7:
            total += c * (j - 6) * pow(r, j - 6, P)
        if j <= 5:
            total += c * (6 - j) * pow(r, j + 1, P)
    return total * pow(21, -1, P) % P


def binary_pair(a, b, weight):
    q = factors([a, b])
    g = factors([r for r in ROOTS if r not in (a, b)])
    j = g.copy()
    offset = evaluate(g, b) * (pow(weight, -1, P) - 1) * pow(b - a, -1, P)
    j[0] -= a * offset
    j[1] += offset
    assert (a * evaluate(j, a) + weight * b * evaluate(j, b)) % P == 0
    value = multiply(q, multiply(j, j))
    result = (last_reading(value, a) + weight * last_reading(value, b)) % P
    expected = -7 * pow(3 * (a - b), -1, P) * (1 - pow(weight, -1, P))
    assert result == expected % P
    h = [(pow(a, m, P) + weight * pow(b, m, P)) % P for m in range(1, 7)]
    if weight == 1:
        assert jacobian(q, g) == [7 * t % P for t in reversed(h)]
    for r in ROOTS:
        centered = sum(t * pow(r, -m, P) for m, t in enumerate(h, 1))
        actual = int(r == a) + weight * int(r == b)
        assert (centered - 7 * actual + 1 + weight) % P == 0
    return result


def tangent_ranks():
    a, b = ROOTS[:2]
    single = [pow(a, j, P) for j in range(1, 7)]
    other = [pow(b, j, P) for j in range(1, 7)]
    values = {}
    for label, weight in [("plane", 0), ("union", 1), ("weighted", 2), ("both", None)]:
        dims = []
        for j in range(6):
            if weight is None:
                rows = [single[: j + 1], other[: j + 1]]
            else:
                h = [x + weight * y for x, y in zip(single, other, strict=True)]
                rows = [h[i : i + j + 1] for i in range(6 - j)]
            dims.append(rank(rows, P))
        values[label] = sum(
            dims[k] for i, j, k in product(range(6), repeat=3) if i + j + k == 7
        )
    return values


def mixed_ranks():
    """Septic first mixed readings after the nonzero binary pairing is removed."""
    out = {}
    for k in range(6):
        # R' of degree 3, K of degree 5, T of degree 2. Read x^5 y^5.
        rows = [[int(i + k + j == 5) for j in range(3)] for i in range(4)]
        out[str(k)] = rank(rows, P)
    return out


def septic():
    assert len(ROOTS) == 7 and factors(ROOTS) == [1, 0, 0, 0, 0, 0, 0, 1]
    counts = Counter()
    for a, b in permutations(ROOTS, 2):
        for weight in range(1, P):
            result = binary_pair(a, b, weight)
            assert bool(result) == (weight != 1)
            counts["detected" if result else "integrable_control"] += 1
    return {
        "prime": P,
        "roots": ROOTS,
        "tangent_ranks": tangent_ranks(),
        "mixed_rank_by_first_exponent": mixed_ranks(),
        "weights": dict(counts),
    }


def slice_dimensions(p):
    # Independent Macaulay ranks of all relations of T^2 through degree p+1.
    terms = list(combinations_with_replacement(range(p), 2))
    relations = {}
    for i, a in enumerate(terms):
        for j, b in enumerate(terms):
            relations.setdefault(tuple(sorted(a + b)), []).append((i, j))
    m = len(terms)
    dims = [1, m]
    for k in range(2, p + 2):
        cols = {a: i for i, a in enumerate(combinations_with_replacement(range(m), k))}
        rows = []
        for tail in combinations_with_replacement(range(m), k - 2):
            for rel in relations.values():
                row = [0] * len(cols)
                for x in rel:
                    row[cols[tuple(sorted(tail + x))]] += 1
                rows.append(row)
        dims.append(len(cols) - rank(rows, P))
    return dims


def wedge_sign(mask, other):
    swaps = 0
    while mask:
        bit = mask & -mask
        mask ^= bit
        swaps += (other & (bit - 1)).bit_count()
    return (-1) ** swaps


def diagram_poly(doubles, arcs):
    initial = sum(3 << (2 * i) for i in doubles)
    row = {initial: 1}
    for i, j in arcs:
        new = {}
        for u, v in ((i, j), (j, i)):
            a = 1 << (2 * u)
            b = 2 << (2 * v)
            for x, coeff in row.items():
                new[x | a | b] = coeff * wedge_sign(a, b) * wedge_sign(x, a | b)
        row = new
    return row


def close_matchings(left, right):
    edges = list(left) + list(right)
    loops = 0
    while edges:
        loops += 1
        a, b = edges.pop()
        while a != b:
            k = next(i for i, pair in enumerate(edges) if b in pair)
            u, v = edges.pop(k)
            b = u if b == v else v
    return loops


def diagrams(p):
    nodes = set(range(p))
    result = []
    for k in range(0, p + 1, 2):
        for single in combinations(range(p), k):
            rest = nodes - set(single)
            for j in range(len(rest) + 1):
                for doubles in combinations(sorted(rest), j):
                    for arcs in matchings(single, True):
                        result.append(
                            (single, set(doubles), arcs, diagram_poly(doubles, arcs))
                        )
    return result


def trace_blocks(p):
    full = (1 << (2 * p)) - 1
    data = diagrams(p)
    matrix = []
    nodes = set(range(p))
    sizes = Counter()
    degrees = Counter()
    for single, doubles, arcs, x in data:
        row = []
        degrees[len(doubles) + len(arcs)] += 1
        for other, opp, pairs, y in data:
            value = sum(
                c * wedge_sign(mask, full ^ mask) * y.get(full ^ mask, 0)
                for mask, c in x.items()
            )
            matched = single == other and opp == nodes - set(single) - doubles
            if matched:
                assert abs(value) == 2 ** close_matchings(arcs, pairs)
            else:
                assert value == 0
            row.append(value)
        sizes[sum(bool(x) for x in row)] += 1
        matrix.append(row)
    assert len(data) == comb(2 * p + 2, p + 1) // (p + 2)
    return {
        "dimension": len(data),
        "graded": [degrees[i] for i in range(p + 1)],
        "blocks_by_size": {str(k): v // k for k, v in sizes.items()},
        "ranks": {str(q): rank(matrix, q) for q in (2, 3, 29)},
    }


def run():
    result = {str(p): trace_blocks(p) for p in (1, 2, 3, 4, 5)}
    for p in (1, 2, 3):
        dims = slice_dimensions(p)
        assert dims == [*result[str(p)]["graded"], 0]
        result[str(p)]["direct_quotient_mod29"] = dims
    return {
        "septic": septic(),
        "septic_characters": packets(),
        "signed_words": exterior_signs(),
        "slice": result,
    }


if __name__ == "__main__":
    emit(run)
