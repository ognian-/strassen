"""A certified interval for complete labelled recovery without a damage message."""

from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyeight.weightname import E, mul
from ._units import population, sample

REQUIRES = ("markedweight",)


@cache
def power(a, b):
    if b == 0:
        return E
    if b % 2:
        return mul(a, power(a, b - 1))
    c = power(a, b // 2)
    return mul(c, c)


def verify(w):
    picks = {}
    for i, x in enumerate(population()):
        for j in range(-1, 8):
            c = E
            for k, (b, y) in enumerate(zip(w, x, strict=True)):
                if k != j:
                    c = mul(c, power(y, b))
            assert picks.setdefault(c, i) == i
    return len(picks)


def run(times, inputs):
    w = [6, 27, 58, 87, 23, 7, 92, 9]
    out = {
        "upper": sum(w),
        "weight": w,
        "outputs": verify(w),
        "bill": [],
        "half": [],
        "rules": [],
    }
    with TemporaryDirectory() as d:
        path = Path(d) / "blind"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-o",
                str(path),
                str(Path(__file__).with_name("_blind.cpp")),
            ]
        )
        raw = check_output([path], text=True, input=sample(1025))
    for line in raw.splitlines():
        key, *a = line.split()
        assert key in ("rules", "half", "bill")
        out[key].append(list(map(int, a)))
    assert min(m for m, n in out["half"] if n) == 16
    assert [z[0] for z in out["bill"]] == list(range(32, 73))
    return out
