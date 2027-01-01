"""Common extension costs on three physical requests and three weighted rows."""

from collections import Counter
from itertools import combinations, permutations

from ..fiftynine.addressjets import old
from .horizons import emit
from .orbit import TRIPLE, V, rows_for, signed


def panel(words):
    words = sorted(set(words))
    width = len(words[0])
    for n in range(width + 1):
        for slots in combinations(range(width), n):
            if len({tuple(w[i] for i in slots) for w in words}) == len(words):
                return [len(words), slots]
    raise AssertionError


def triangles():
    original = rows_for(TRIPLE)
    tri = (original[0], original[3], original[6])
    assert [z for s, t, z in signed(tri)] in ([2, 0], [0, 2])
    c = dict.fromkeys(V, 1)
    c.update({1: -1, 16: 2, 19: 2, 25: 2})
    # One row and any two rows can propagate a nonzero common choice.
    assert {tuple(i for i, t in row) for row in tri} == {(0, 1), (0, 2), (1, 2)}
    answers = [(0,) * 5]  # Any rational target, by the unequal norms.
    for r in range(5):
        d = {t * pow(16, r, 33) % 33: v for t, v in c.items()}
        answers.append(
            tuple(
                int(
                    sum(
                        s * prod3(d, word, pow(16, h, 33)) for s, word, z in signed(tri)
                    )
                    == 0
                )
                for h in range(5)
            )
        )
    assert answers[1:] == [tuple(int(i == j) for j in range(5)) for i in range(5)]
    return {"terms": signed(tri), "answers": answers, "panel": panel(answers)}


def prod3(d, word, m):
    i, j, k = word
    return d[i * m % 33] * d[j * m % 33] * d[k * m % 33]


def lines():
    tables = [x[0] for x in old(60, "observations_controller")["types"]]
    assert tables == [32768, 57344, 61440, 61568, 61664, 65534]
    moves = [r for r in combinations(range(1, 8), 3) if r[0] ^ r[1] ^ r[2] == 0]
    assert len(moves) == 7
    histories = set()
    words = set()
    classes = {}
    for a, b, c in permutations(range(1, 8), 3):
        if a ^ b == c:
            continue
        T = (0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)
        u, v = T.index(7), T.index(4)
        readings = tuple(
            tuple((w >> (8 * d + q)) & 1 for w in tables for d in (0, 1)) for q in T
        )
        assert all(readings[i][1] == (i == u) for i in range(8))
        assert all(readings[i][3] ^ readings[i][5] == (i == v) for i in range(8))
        slopes = tuple(x[5] for x in readings)
        histories.add(readings)
        responses = []
        for i, j, k in moves:
            H = tuple(
                x ^ y ^ z for x, y, z in zip(readings[i], readings[j], readings[k])
            )
            assert H[1] == (u in (i, j, k)) and H[3] == (v in (i, j, k))
            responses.append(H)
        words.add(tuple(responses))
        classes.setdefault((u, v), set()).add(slopes)
    assert len(histories) == 84 and len(words) == len(classes) == 42
    for (u, v), slopes in classes.items():
        first, second = sorted(slopes)
        assert [x for x in range(8) if first[x] == second[x]] == sorted(
            [0, u, v, u ^ v]
        )
    # Universal check of common extension on each line and each answer word.
    for i, j, k in moves:
        dots = Counter(
            tuple((w & h).bit_count() % 2 for h in (i, j, k)) for w in range(8)
        )
        assert dots == {(x, y, x ^ y): 2 for x in range(2) for y in range(2)}
    first = panel([tuple(w[1] for w in y) for y in words])
    full = panel(words)
    assert len(first[1]) == len(full[1]) == 3
    return {
        "lines": moves,
        "first": first,
        "both": full,
        "functions": len(histories),
        "slope_choices_per_response": sorted(
            Counter(map(len, classes.values())).items()
        ),
    }


def run():
    return {"weighted": triangles(), "controller": lines()}


if __name__ == "__main__":
    emit(run)
