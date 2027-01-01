"""Read back the prefix of a successful longer template under the smaller law."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import past
from ._write import emit
from .choicesgrow import MORE as INITIAL

MORE = (
    INITIAL.replace("q=4;q<=18;q++", "q:{9,11,18,15}")
    .replace("seed=63711", "seed=64679; Word found{}")
    .replace("trial<5", "trial<(q==18?6:1)")
    .replace(
        "Word keep{};cin>>Q; for(int i=0;i<r-7;i++)cin>>keep[i];",
        "Word keep{};Q=1000000007;if(q<15){for(int i=0;i<r;i++)cin>>keep[i];}if(q==15){if(!found[0])continue;keep=found;}",
    )
    .replace("j<r-7?keep[j]", "q!=18?keep[j]")
    .replace("den=64+16*trial", "den=55+12*trial")
    .replace("q*q*360", "q*q*470")
    .replace("++hits>6", "++hits>13")
    .replace("cout<<q<<", "if(q==18)found=F;cout<<q<<", 1)
)


def run():
    starts = {
        q - 3: (Q, z[0][:-7])
        for q, t, r, n, a, c, *z in past(63, "choicesperiodtail")
        if q in (12, 14)
        for Q in (1000000007,)
    }
    payload = "\n".join(" ".join(map(str, starts[q][1])) for q in (9, 11))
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
        Q = 1000000007
        row = [q, t, r, n, steps, cost, Q]
        print(row, flush=True)
        if z:
            w = z[:r]
            x = z[r : r + 3 * q]
            raw = z[r + 3 * q :]
            if q < 15:
                assert w == starts[q][1]
            if q == 15:
                assert w == data[-1][7][:-7]
            assert all(0 < a < Q // 2 for a in w)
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
