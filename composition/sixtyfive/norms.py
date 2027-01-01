"""Census of variable-height reports over a continuously varying norm."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ..sixtyfour.dimensions import candidates
from ._write import emit

BASE = 10**7


def generate(cap, total, vertical):
    rows = [str(total + 1)]
    for p, g in candidates(cap, total, BASE):
        if bool(p[2]) == vertical:
            continue
        axis = (0 if p[1] else 1) if vertical else 0
        L = [(a, v[axis], v[2 if vertical else 1]) for a, v in g]
        rows.append(" ".join(map(str, [len(g), *sum(L, ())])))
    return "\n".join(rows) + "\n"


def exact_source():
    path = Path(__file__).parents[1] / "sixtythree" / "markcost.cpp"
    # Same ordered elimination and pruning, now with arbitrary precision
    code = path.read_text().replace("long long considered", "long considered")
    code = code.replace("long long", "mpz_class").replace("(__int128)", "")
    code = code.replace(
        "int j, int k) {\n      return", "int j, int k) -> mpz_class {\n      return"
    )
    code = code.replace("? 0 : q *", "? mpz_class(0) : q *")
    return "#include <gmpxx.h>\n" + code


def run():
    data = []
    with TemporaryDirectory() as d:
        path = Path(d) / "exact.cpp"
        path.write_text(exact_source())
        exe = path.with_suffix("")
        subprocess.run(
            ["g++", "-std=c++20", "-O2", str(path), "-o", str(exe), "-lgmpxx", "-lgmp"],
            check=True,
        )
        fast = Path(d) / "small"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O2",
                str(Path(__file__).parents[1] / "sixtythree" / "markcost.cpp"),
                "-o",
                str(fast),
            ],
            check=True,
        )
        for vertical in [False, True]:
            for cap, total in [(5, 35), (15, 26)]:
                answer = subprocess.check_output(
                    [exe if vertical else fast],
                    input=generate(cap, total, vertical),
                    text=True,
                )
                a, b = map(int, answer.split())
                data.append(
                    {
                        "vertical": vertical,
                        "cap": cap,
                        "total": total,
                        "planes": a,
                        "lists": b,
                    }
                )
    return {"base": BASE, "panels": data}


if __name__ == "__main__":
    emit(run)
