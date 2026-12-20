"""Keep both lists of prefix addresses below an explicit residual ceiling."""

from pathlib import Path
from subprocess import check_output, run as command
from tempfile import TemporaryDirectory
from ..twentysix.representations import (
    source,
    row,
    batch,
    costs,
    full,
    Counter,
    LETTERS,
    complete,
)
from .common import get, XXIV, XXV


def tables():
    panel = get("common_order", XXIV)["compact"]
    letters = [row(i) for i in range(256)] + [panel["extra"]]
    info = batch(letters)
    return letters, info, [list(costs([*info[:3], info[2]])), list(costs(info))]


def scan(times, inputs, ceiling, strata=range(3, 6)):
    panel = get("representations")
    letters, info, (table, ix) = tables()
    assert len(complete(table)) == len(panel["completions"]) == 765
    controls = []
    for n, w, r in [get("representations", XXV)["trials"][-1], panel["trials"][0]]:
        assert full(letters, info, Counter(dict(zip(LETTERS, w)))) == r
        assert n in (sum(w), 128 + sum(w))
        controls.append([128 + sum(w), w])
    assert (
        full(letters, info, Counter(dict(get("common_order", XXIV)["compact"]["base"])))
        == get("representations", XXV)["controls"]
    )
    out = {}
    with TemporaryDirectory() as d:
        path = Path(d) / "prefix.cpp"
        path.write_text(
            source(False).replace("{304, 304}", "{%d, %d}" % (ceiling, ceiling))
        )
        exe = path.with_suffix("")
        command(["g++", "-O3", path, "-o", exe], check=True)
        for z in strata:

            def collect(t):
                data = "1\n" + "\n".join(
                    " ".join(map(str, [a + z * c, b + z * c, 0, *v]))
                    for a, b, c, *v in t
                )
                return [
                    list(map(int, line.split()))
                    for line in check_output([exe], input=data, text=True).splitlines()
                ]

            out[z] = [collect(table), collect(ix)]
    return dict(controls=controls, orders=out, ceiling=ceiling)


def run(times, inputs):
    return scan(times, inputs, 111)
