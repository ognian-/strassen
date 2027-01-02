"""Pending positive cohorts. Lower bound paying only forced leaves at tight depth."""

from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ..sixtyfour import movement_lengths as d
from ._write import emit


def run():
    source = Path(d.old.__file__).with_suffix(".cpp")
    cpp = d.CPP
    cpp = (
        cpp[: cpp.index("int pos=cost")]
        + """
            int coefficient=2*m-(1<<(d-1));
            int pos=coefficient*target(R,k-1,b-d),profile=0;
            """
        + cpp[cpp.index("if(pos>=cost)") :]
    )
    cpp = cpp.replace(
        "if (!solo(H,k,b)) return INF;"
        if "if (!solo" in cpp
        else "if(!solo(H,k,b)) return INF;",
        "if(!solo(H,k,b)) return INF; if(solo(H,k,b-1))return 0;",
    )
    assert "b-1))return 0;" in cpp
    cpp = cpp.replace("show(root,6,29);", "")
    cpp = cpp.replace("if(!pos)break;", "")
    src = "#include <set>\n" + source.read_text().split("int main()")[0] + cpp
    with TemporaryDirectory() as t:
        exe = Path(t) / "price"
        execute(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-I",
                source.parent,
                "-x",
                "c++",
                "-",
                "-o",
                exe,
            ],
            input=src,
            text=True,
            check=True,
        )
        s = list(map(int, check_output([exe], text=True, input="").split()))
        print(s, flush=True)
    records = d.read("movement_lengths", 64)
    t = []
    for k, b, w, c, *h in records["used"]:
        if w < 0:
            continue
        i, m = divmod(w % 256, 16)
        R = h[:i] + h[i + 1 :]
        if k <= 1 or len(R) == k - 1 or m < 2:
            continue
        lengths = d.words(m)[w // 256]
        if len(set(lengths)) != 1:
            continue
        v = next(
            (
                x
                for x in records["used"]
                if x[0] == k - 1 and x[1] == b - 1 - lengths[0] and x[4:] == R
            ),
            None,
        )
        if v and v[2] >= 0 and v[2] % 16 > 1 and v[1] >= 6:
            t.append([k, b, w, h, v])
    return {"lower": s, "interleaving": max(t, key=lambda p: p[1])}


if __name__ == "__main__":
    emit(run)
