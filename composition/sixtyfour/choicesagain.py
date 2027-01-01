"""Second continuation on the five stalled lifts, increasing the long window."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import past
from ._write import emit
from .choicesgrow import MORE as INITIAL

MORE = (
    INITIAL.replace("q=4;q<=18;q++", "q:{12,13,14,16,18}")
    .replace("seed=63711", "seed=64119")
    .replace("trial<5", "trial<4")
    .replace("den=64+16*trial", "den=(q%3==1?192:72)+16*trial")
    .replace("q*q*360", "q*q*(q%3==1?900:415)")
    .replace("++hits>6", "++hits>9")
)


def run():
    starts = {1: (1009000000, [3000000, 96000000, 121000000])}
    for b in ("choicesperiod", "choicesperiodfine", "choicesperiodtail"):
        for q, i, _r, _n, _steps, _cost, *row in past(63, b):
            if i >= 0:
                starts[q] = (1000000007, row[0])
    payload = "\n".join(
        " ".join(map(str, [starts[q][0], *starts[q][1]])) for q in (9, 10, 11, 13, 15)
    )
    with TemporaryDirectory() as d:
        path = Path(d) / "grow"
        check_output(
            ["g++", "-x", "c++", "-std=c++20", "-O3", "-", "-o", str(path)],
            input=MORE,
            text=True,
        )
        s = check_output([str(path)], text=True, input=payload + "\n")
    data = []
    for line in s.splitlines():
        q, t, r, n, steps, cost, *z = map(int, line.split())
        Q, W = starts[q - 3]
        row = [q, t, r, n, steps, cost, Q]
        print(row, flush=True)
        if z:
            w = z[:r]
            x = z[r : r + 3 * q]
            raw = z[r + 3 * q :]
            assert w[:-7] == W and all(0 < a < Q // 2 for a in w)
            assert len(raw) == 3 * q * r
            cols = [raw[3 * q * i : 3 * q * (i + 1)] for i in range(r)]
            assert [sum(c) for c in cols] == [
                4 * q * ((n + r - 1 - i) // r) for i in range(r)
            ]
            assert all(
                (sum(f * u for f, u in zip(w, c)) - x[j]) % Q == 0
                for j, c in enumerate(zip(*cols))
            )
            row.extend([w, x, cols])
        data.append(row)
    return data


if __name__ == "__main__":
    emit(run)
