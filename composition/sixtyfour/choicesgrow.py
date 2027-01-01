"""Lift each earlier shortest fee period by retaining every old position."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import past
from ..sixtythree.choicesperiod import CPP
from ._write import emit

MORE = (
    CPP.replace("Q=1000000007,P=101,D=48;", "P=101,D=60;int Q;")
    .replace("q=2;q<=15;q++", "q=4;q<=18;q++")
    .replace(
        "int best=0",
        "Word keep{};cin>>Q; for(int i=0;i<r-7;i++)cin>>keep[i];int best=0",
    )
    .replace("trial<4", "trial<5")
    .replace(
        "F[j]=Q/64+seed%(Q/32);",
        "int den=64+16*trial; F[j]=j<r-7?keep[j]:Q/den+seed%(Q/den*2);",
    )
    .replace("V x{};", "int hits=0;V x{};")
    .replace("int cap=12000+(q>=9)*44000+(q>=12)*71000", "int cap=q*q*360")
    .replace("++cost>80", "++hits>6")
    .replace("Table R{},U{};", "cost++;Table R{},U{};")
)


def run():
    starts = {1: (1009000000, [3000000, 96000000, 121000000])}
    for b in ("choicesperiod", "choicesperiodfine", "choicesperiodtail"):
        for q, i, _r, _n, _steps, _cost, *row in past(63, b):
            if i >= 0:
                starts[q] = (1000000007, row[0])
    payload = "\n".join(
        " ".join(map(str, [starts[q][0], *starts[q][1]])) for q in range(1, 16)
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
