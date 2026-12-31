"""The next Walsh shells after the five-cell impossibility."""

from ..fiftyseven._magnitudes import cells
from .cells import census, classify


def run(times=None, inputs=None):
    panels = []
    for n, counts, words in census(6):
        assert all(sum(x[3] for x in cells(n, w)[1].values()) == 6 for w in words)
        panels.append(
            {"n": n, "stages": counts, "words": len(words), **classify(n, words)}
        )
    assert [g["n"] for g in panels] == [5, 4]
    return panels
