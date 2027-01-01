"""Independent unrestricted fourth-address check of the second 530 control."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._write import emit
from .rightsets_bins import WRAP, bins, m


def run():
    old = m.read("rightsets_marks", 60)["examples"]
    M = m.Game()
    G, _ = m.source()
    cases = []
    for e in old:
        s = m.reshape(e)
        for mask in m.addresses(s):
            cases.append((s, e["arrival"], mask))
    s, target, a = cases[4]
    Z, K, V, W = s
    assert list(Z) == [530, 1, 128, 6, 636] and a == 6
    key = (1, a, sum(V), 13, *m.chunks(target), *Z, *K, *V, *W)
    src = Path(m.__file__).with_name("rightsets_sibling.cpp").read_text()
    hook = "  if (on || d < 3 || cap < 0)"
    wrap = "\n".join(line for line in WRAP.splitlines() if "attempt={" not in line)
    assert src.count(hook) == 1 and "57" not in wrap
    # Compare every live mask. Prioritize a known feasible choice to
    # reduce the remaining ceiling. Skip cache entries of address-specific
    # states at depth 4 since each such call is made just once per bin.
    src = src.replace(hook, wrap + "\n" + hook)
    src = src.replace(
        "if (on || d < 3 || cap < 0)", "if (on || d < 3 || cap < 0 || (freeze && d==4))"
    )
    with TemporaryDirectory() as d:
        path = Path(d) / "control"
        check_output(
            ["g++", "-x", "c++", "-", "-std=c++20", "-O3", "-march=native", "-o", path],
            input=src,
            text=True,
        )
        line = check_output([path], input=m.data(G, {key: 0}), text=True)
    _, _, bill, *r = map(int, line.split())
    tree = r[12:]
    assert bill <= 13
    v, obs, _ = bins(M, s, target, a, tree)
    assert v == bill
    return {"minimum": bill, "bins": obs, "policy": tree}


if __name__ == "__main__":
    emit(run)
