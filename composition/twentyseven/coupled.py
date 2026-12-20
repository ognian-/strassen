"""Separate full-order prices and branch on integer row counts."""

from tempfile import TemporaryDirectory
from pathlib import Path
from subprocess import check_output, run as command
from .representations import tables
from ..twentysix.representations import source
from .common import get, HERE


def program():
    code = source(False).split("  for (int side = 0; side < 2; side++) {")[0]
    assert code.endswith("  }\n")
    code = code.replace("static bool seen[1024];", "").replace(
        "Row blind(int mask)", "bool seen[1024];Row blind(int mask)"
    )
    code = code.replace("[128]", "[384]").replace("<= 128", "<= 384")
    code = code.replace(
        "int combine(", "#include <cmath>\ndouble solution[12];\nint combine("
    )
    code = code.replace("it < 40", "it < 240")
    # Rescale rows to find useful multipliers on differently sized bills.
    code = code.replace("double a[K + 1]", "double scale0[384]; double a[K + 1]")
    code = code.replace(
        "auto &d = inequalities[i];\n    for",
        """auto &d = inequalities[i];
    scale0[i]=1;
    for(int q:ids)scale0[i]=max(scale0[i],double(abs(d[q])));
    for""",
    )
    code = code.replace("= -d[ids[j]];", "= -d[ids[j]]/scale0[i];").replace(
        "= -(d[side] + d[8]);", "= -(d[side] + d[8])/scale0[i];"
    )
    code = code.replace("min(y, 1000.) * 1e10", "min(y/scale0[i], 1000.) * 1e13")
    code = code.replace(
        "  exact(-1);",
        "  for(int j=0;j<K;j++)solution[ids[j]]=a[K][m+j];\n  exact(-1);",
    )
    code = code.replace(
        "void lower(vector<int> p)",
        (HERE / "coupled.inc").read_text() + "\nvoid lower(vector<int> p)",
    )
    return code + "  capture(total,eq);\n}\n" + (HERE / "branch.inc").read_text()


def run(times, inputs):
    panel = get("representations", inputs)
    _, _, laws = tables()
    out = []
    with TemporaryDirectory() as d:
        path = Path(d) / "coupled.cpp"
        path.write_text(program())
        exe = path.with_suffix("")
        command(["g++", "-O3", path, "-o", exe], check=True)
        for z in range(3, 6):
            width, ix = panel["orders"][str(z)]
            cut = min([111, *[v[1] for v in get("representations")["bounds"][z - 3]]])
            limit = 111
            selected = [
                [j for j, v in enumerate(tab) if v[1] < limit] for tab in (width, ix)
            ]
            data = [[limit]]
            for costs, tab, js in zip(laws, (width, ix), selected):
                data.extend([x + z * a, y + z * a, 0, *w] for x, y, a, *w in costs)
                data.append([len(js)])
                data.extend([tab[j][0], len(tab[j]) - 2, *tab[j][2:]] for j in js)
            raw = check_output(
                [exe], input="\n".join(" ".join(map(str, t)) for t in data), text=True
            )
            saved = [list(map(int, line.split())) for line in raw.splitlines()]
            for t in saved:
                t[2] = max(t[2], width[selected[0][t[0]]][1], ix[selected[1][t[1]]][1])
            out.append(
                dict(
                    z=z,
                    old=cut,
                    limit=limit,
                    selected=selected,
                    saved=saved,
                    lower=max(cut, min([limit, *[r[2] for r in saved]])),
                )
            )
    return out
