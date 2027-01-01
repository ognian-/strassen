"""Cap repeated rank failures per template at twelve and fourteen."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._write import emit
from .choicesperiod import CPP

EXTRA = (
    CPP.replace("q=2;q<=15;q++", "q:{12,14}")
    .replace("trial<4", "trial<12")
    .replace("seed=63711", "seed=65127")
    .replace(
        "F[j]=Q/64+seed%(Q/32);",
        "int d=48+(trial%6)*16;F[j]=Q/d+seed%(2*Q/d);",
    )
    .replace("12000+(q>=9)*44000+(q>=12)*71000", "q*q*420")
    .replace("V x{};", "int tries=0; V x{};")
    .replace("++cost>80", "++tries>18")
    .replace("Table R{},U{};", "cost++; Table R{},U{};")
)


def run():
    with TemporaryDirectory() as d:
        path = Path(d) / "period"
        check_output(
            ["g++", "-x", "c++", "-std=c++20", "-O3", "-", "-o", str(path)],
            input=EXTRA,
            text=True,
        )
        s = check_output([str(path)], text=True)
    data = []
    for line in s.splitlines():
        q, seed, r, n, steps, cost, *z = map(int, line.split())
        print(q, seed, r, n, steps, cost, flush=True)
        item = [q, seed, r, n, steps, cost]
        if z:
            w = z[:r]
            x = z[r : r + 3 * q]
            raw = z[r + 3 * q :]
            assert len(raw) == 3 * q * r
            cols = [raw[3 * q * i : 3 * q * (i + 1)] for i in range(r)]
            assert [sum(c) for c in cols] == [
                4 * q * ((n + r - 1 - i) // r) for i in range(r)
            ]
            assert x == [
                sum(f * u for f, u in zip(w, c)) % 1000000007
                + x[i] // 1000000007 * 1000000007
                for i, c in enumerate(zip(*cols))
            ]
            item.extend([w, x, cols])
        data.append(item)
    return data


if __name__ == "__main__":
    emit(run)
