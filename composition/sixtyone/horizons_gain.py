"""One common positive scale per history on a free signed menu."""

from pathlib import Path
from subprocess import run as invoke
from tempfile import TemporaryDirectory

from .horizons import emit
from .horizons_spiral import replay, samples, script


def run():
    x, y = samples()
    for a in (x, y):
        assert abs(a).max() <= 14 and not (a % 2).any()
    with TemporaryDirectory() as d:
        path = Path(d) / "gain"
        invoke(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-DGAIN",
                str(Path(__file__).with_name("horizons_spiral.cpp")),
                "-o",
                str(path),
            ],
            check=True,
        )
        text = invoke(
            [str(path)], input=script(x, y), capture_output=True, text=True, check=True
        ).stdout
    result = replay(x, y, text)
    assert not result["gain_collisions"]
    return result


if __name__ == "__main__":
    emit(run)
