"""A three-bit header at the minimum truthful depth."""

from pathlib import Path

from ..fiftyfive.stopaddress import games
from ..fiftysix import bookbounds
from ..fiftysix._datescope import books, replay
from ._write import emit


def run():
    _, A, V, _ = list(games())[1]
    T = next(
        bookbounds.unpack(v.split()[-1])
        for v in Path(bookbounds.__file__)
        .with_name("_largequeries.txt")
        .read_text()
        .splitlines()
        if v.startswith("n6e ")
    )
    tests = []
    for b, p in [(2, [6] * 6), (3, [4, 4, 5, 5, 5, 5])]:
        q = [4] * 6
        book = books(p, q, b)
        events = replay(V, A, T, book, b)
        assert events[0] == 17 and max(d for (k, d, l), n in events[-1] if k == 0) == 11
        tests.append([b, book, events])
    return {"size": len(T), "controls": tests}


if __name__ == "__main__":
    emit(run)
