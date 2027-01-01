"""Unknown guard endpoints, four surviving signed trace observations."""

from collections import Counter
from itertools import combinations, product

from ..sixtyfour.guards import triple
from ..sixtythree.guards import LETTERS, gram, legal
from ._write import emit

PANEL = [
    "gggg",
    "ghGG",
    "gggh",
    "ghgH",
    "Ghgg",
    "GhGG",
    "Ghgh",
    "GHgH",
    "hggg",
    "hhGG",
    "hggh",
    "hGGH",
    "HGhg",
    "HGhG",
    "HHGh",
]


def proper(v):
    return any(
        len(v) % j == 0 and v == v[:j] * (len(v) // j)
        for j in range(1, len(v) // 2 + 1)
    )


def run():
    assert all(legal(w) for w in PANEL)
    g = list(map(gram, PANEL))
    minors = [
        abs(sum(t * u for t, u in zip(triple(a, b, c), d, strict=True)))
        for a, b, c, d in combinations(g, 4)
    ]
    assert min(minors) > 0
    legal_sets = [
        "".join("1" if legal(a + w + b) else "0" for w in PANEL)
        for a, b in product(LETTERS, repeat=2)
    ]
    assert len(set(legal_sets)) == 16
    powers = {}
    for n in range(1, 8):

        def generate(prefix, n=n):
            if len(prefix) == n:
                yield prefix
                return
            for a in LETTERS:
                if legal(prefix[-1:] + a):
                    yield from generate(prefix + a)

        p = Counter(
            sum(legal(w + v + w[0]) and proper(w + v) for v in PANEL)
            for w in generate("")
        )
        powers[n] = dict(p)
    return {
        "words": PANEL,
        "minors": len(minors),
        "minimum": min(minors),
        "legal": legal_sets,
        "powers": powers,
    }


if __name__ == "__main__":
    emit(run)
