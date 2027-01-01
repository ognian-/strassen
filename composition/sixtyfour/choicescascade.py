"""Restart three stalled lifts from the already extended shorter templates."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import past
from ._write import emit
from .choicesgrow import MORE as INITIAL

MORE = (
    INITIAL.replace("q=4;q<=18;q++", "q:{12,14,18}")
    .replace("seed=63711", "seed=64389")
    .replace("trial<5", "trial<6")
    .replace("den=64+16*trial", "den=52+9*trial")
    .replace("q*q*360", "q*q*440")
    .replace("++hits>6", "++hits>11")
)


def run():
    starts = {
        q: (Q, z[0])
        for q, t, r, n, a, c, Q, *z in past(64, "choicesgrow")
        if q in (9, 11, 15)
    }
    payload = "\n".join(
        " ".join(map(str, [starts[q][0], *starts[q][1]])) for q in (9, 11, 15)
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
