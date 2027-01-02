"""Close the two all-positive mate receipts on the unprojected support."""

from ..fortyseven.common import past
from ..sixtyfive.choicesends import game
from ._write import emit


def trial(c):
    V = [
        (w, x)
        for w, x, m in past(54, "hubreads")["masks"]
        if w >> 8 & 3 and w >> 10 == 0
    ]
    assert len(V) == 96

    def rows(k):
        q = []
        for w, x in V:
            p = w & 15
            if (k == 1 and p not in (9, 3)) or (k == 2 and p not in (3, 5, 6, 9)):
                continue
            y = (w >> 4) + ((p & 1) << 7) + ((p >> 3 & 1) << 6)
            v = w >> 4
            q.append((y, x, 2 - (0 if v & 3 and v & 12 else c)))
        return q

    a = rows(1)
    records = []
    for h in range(11 - 2 * c, 14 - 2 * c):
        y, n = game(a, [h] * 3, 7)
        records.append([h, n, y])
        print(c, h, n, y is not None, flush=True)
        if y is not None:
            break
    return records


def run():
    return [trial(c) for c in (1, 2)]


if __name__ == "__main__":
    emit(run)
