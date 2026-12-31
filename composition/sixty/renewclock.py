"""Two physical clocks, signed pilot comparisons and the marked quartet."""

import argparse
import json
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path

from ..fiftynine.jacobi import area, matrix
from ..fiftynine.shortbands import LIMITS, recover
from ..fortyseven.common import past


def states():
    # c and b indicate which quantity was retained. Each triple of signs
    # consists of the character and the endpoint gauges on a flag triangle.
    laws = []
    for c, b in product(range(2), repeat=2):
        words = []
        for t, x, y in product(range(2), repeat=3):
            if (t and c) or ((x or y) and b):
                continue
            words.append((t ^ x) + 2 * (t ^ x ^ y) + 4 * (t ^ y))
        weights = [Q(3 - 2 * s.bit_count(), 3) for s in words]
        assert sum(weights) == len(words) * c * b
        laws.append(
            [c, b, sorted(words), str(sum(x * x for x in weights) / len(words))]
        )
    return laws


def variance(rho):
    fixed = []
    stop = []
    for r in range(1, 41):
        q = Q(1, 2**r)
        v = (rho + q / (1 - q)) * (1 - rho)
        fixed.append(2 * r * v)
        stop.append(2 * (rho * r + (1 - rho) * 2 * (1 - q)) * v)

    def opt(costs):
        v = min(costs)
        return [[i + 1 for i, c in enumerate(costs) if c == v], str(v)]

    return [opt(fixed), opt(stop)]


def bids():
    # Each record is already a quadrature value for a pair of opposed laws.
    # Treat archived decimal numbers as exact inputs only for sign mixing.
    baseline = past(59, "leak")
    pairs = past(59, "doubleball")
    result = []
    for record in pairs:
        m, name, k = (record[a] for a in ("dimension", "law", "k"))
        a = [Q(str(x)) for x in record["paired"]]
        b = [Q(str(x)) for x in record["independent"]]
        for D in (2, 4, 16, 256):
            rho = Q(1, D)
            tag = []
            for shared, fresh in zip(a, b, strict=True):
                plus = rho * shared + (1 - rho) * fresh / 2
                minus = (1 - rho) * fresh / 2
                assert plus - minus == rho * shared
                tag.append(float(plus - minus))
            c = recover(2**-k, m, tag)
            winner = min(LIMITS, key=lambda u: abs(LIMITS[u] - c))
            assert abs(c - record["coefficient"]) < 1e-7
            d = baseline[len(result)]
            assert d[:4] == [m, name, k, D]
            result.append([m, name, k, D, d[5][0], winner, round(c, 8)])
    return result


def scalar(x):
    assert x % 13
    return int(pow(x, 6, 13) == 12)


def posterior(B, i, j, p, c):
    # Enumerate all second exponents divided by the gain of the first epoch.
    # Keep both the hidden renewal branch and the retained one.
    known = defaultdict(lambda: [Q(), Q()])
    ordinary = defaultdict(lambda: [Q(), Q()])
    for k, I in enumerate([i, j]):
        for u in range(1, 13):
            r = B[I] * u % 13
            prior = (p / 12 + int(u == 1) * (1 - p)) / 2
            ordinary[r][k] += prior
            known[(r, scalar(u))][k] += prior
    assert len(ordinary) == 12
    paid = sum(min(w) for w in known.values())
    raw = sum(min(w) for w in ordinary.values())
    policy = []
    cost = Q()
    for r, q in ordinary.items():
        w = sum(q)
        fill = sum(min(known[(r, z)]) for z in range(2))
        if fill + c * w < min(q):
            policy.append(r)
            cost += fill + c * w
        else:
            cost += min(q)
    return [str(raw), str(paid), str(cost), sorted(policy)]


def compare(F, G, p, one, two):
    # Estimate the braid label after two ordinary readings and zero to two
    # character pilots. Uniform initial gain and independent uniform redraw.
    laws = defaultdict(lambda: [Q()] * 4)
    for i in range(4):
        for a, b in product(range(1, 13), repeat=2):
            token = (a * F[i] % 13, b * G[i] % 13, scalar(a) * one, scalar(b) * two)
            laws[token][i] += (p / 12 + int(a == b) * (1 - p)) / 48
    return sum(map(max, laws.values()))


def marked():
    matrices = [
        matrix(word) for word, *_ in past(59, "colourcheck")["quartet"]["readings"]
    ]
    vectors = [(1, 0)] + [(r, 1) for r in range(13)]
    Qs = [[area(m, v, 13) for m in matrices] for v in vectors]
    signs = [list(map(scalar, r)) for r in Qs]
    pairs = []
    for i, j in combinations(range(len(vectors)), 2):
        size = len(set(zip(signs[i], signs[j], strict=True)))
        assert size <= 3
        if (
            size == 3
            and len(
                {a * pow(b, -1, 13) % 13 for a, b in zip(Qs[i], Qs[j], strict=True)}
            )
            == 4
        ):
            pairs.append([i, j])
    triples = [
        c
        for c in combinations(range(len(vectors)), 3)
        if len(set(zip(*(signs[i] for i in c), strict=True))) == 4
    ]
    branches = [8, 3, 1]
    leaves = [(signs[8][i], signs[(3, 1)[signs[8][i]]][i]) for i in range(4)]
    assert len(set(leaves)) == 4
    first = Qs[0]
    second = [area(m, (1, 2), 13) for m in matrices]
    assert first == [7] * 4 and second == [4, 10, 6, 5]
    assert scalar(second[0]) == scalar(second[1])
    tested = []
    universal = [i for i, L in enumerate(signs) if L[0] != L[1]]
    assert pairs and universal
    B = Qs[universal[0]]
    for p in (Q(0), Q(1, 10), Q(1, 2), Q(12, 19), Q(3, 4), Q(1)):
        nominal = posterior(B, 0, 1, p, Q(1, 9))
        expected = min(Q(1, 9), p / 12 + (10 * p / 12) / 9)
        assert (
            Q(nominal[0]) == p / 2 and not Q(nominal[1]) and Q(nominal[2]) == expected
        )
        control = posterior(second, 0, 1, p, Q(1, 9))
        assert Q(control[0]) == Q(control[1]) == p / 2
        scores = [compare(first, second, p, 0, j) for j in (0, 1)]
        scores.append(compare(Qs[pairs[0][0]], Qs[pairs[0][1]], p, 1, 1))
        assert scores == [1 - 3 * p / 4, 1 - p / 2, 1 - p / 4]
        tested.append([str(p), nominal, control, list(map(str, scores))])
    return {
        "v": vectors,
        "exponents": Qs,
        "quadratic": signs,
        "pairs": pairs,
        "triples": triples,
        "tree": [branches, leaves],
        "first_two": universal,
        "tests": tested,
    }


def clock():
    out = []
    for panel in past(60, "calibrationsclock")["panels"]:
        C = panel["duration"]
        rows = []
        for _, a, b, _ in C[2:]:
            p, q = 1 - Q(b, C[0][1]), 1 - Q(a, C[0][2])
            assert (p > Q(12, 19)) == (q > Q(12, 19)) and not p <= Q(12, 19) <= q
            estimates = [p, q, 3 * p, 3 * q, 40 * p, 40 * q]
            rows.append([list(map(str, estimates)), p > Q(12, 19)])
        out.append([panel["cap"], rows])
    return out


def run():
    return {
        "partial": states(),
        "marked": marked(),
        "population": bids(),
        "clock": clock(),
        "sharing": [[D, *variance(Q(1, D))] for D in (2, 4, 16, 256)],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    file = parser.parse_args().out
    file.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
