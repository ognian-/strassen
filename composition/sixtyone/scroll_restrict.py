"""Literal degree-eleven restriction on each signed cubic scroll."""

import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from .scroll_surface import setup

P, ROOT, C = 331, 79, 80


def reduce_k(x):
    return sum(a * pow(ROOT, i, P) for i, a in enumerate(x.n)) * pow(x.d, -1, P) % P


def grid(sign, zero=False):
    data = setup(sign)
    assert pow(ROOT, 33, P) == 1 and pow(ROOT, 11, P) != 1 and pow(ROOT, 3, P) != 1
    assert C * C % P == reduce_k(data["C2"])
    d, h = [reduce_k(data[k]) for k in ("d", "h")]
    ci, ri, si = [reduce_k(1 / data[k]) for k in ("c", "r", "s")]
    M = [[reduce_k(x) for x in row] for row in data["M"]]
    for z in range(34):
        for t in range(67 - z):
            v = (ci * t, C * (z - h * t * t), C * (t * z - d), ri, si * t * t)
            y = [sum(x * b for x, b in zip(row, v)) % P for row in M]
            assert (
                sum(y[i] ** 2 * y[(i + 1) % 5] for i in range(5))
                + reduce_k(data["theta3"]) * (ci * t) ** 3
            ) % P == 0
            if zero:
                y[0] = 0
            yield [y[i] ** 2 * y[(i + 1) % 5] % P for i in range(5)]


def check(binary, sign, zero=False):
    rows = list(grid(sign, zero))
    lines = [f"{P} 1365 {len(rows)}"] + [" ".join(map(str, row)) for row in rows]
    rank, used, missing = subprocess.check_output(
        [binary], text=True, input="\n".join(lines) + "\n"
    ).splitlines()
    rank = int(rank)
    used = list(map(int, used.split()))
    missing = list(map(int, missing.split()))
    assert rank == len(set(used)) == 1365 - len(set(missing))
    if zero:
        assert rank <= 78
    return {
        "sign": sign,
        "zero": zero,
        "rank": rank,
        "pivots": used if not zero else None,
        "missing": missing if not zero else None,
    }


def run():
    with TemporaryDirectory() as d:
        binary = Path(d) / "restrict"
        subprocess.run(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-o",
                binary,
                Path(__file__).with_suffix(".cpp"),
            ],
            check=True,
        )
        return {
            "p": P,
            "xi": ROOT,
            "C": C,
            "sections": [check(binary, s) for s in (1, -1)],
            "degenerate": check(binary, 1, True),
        }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
