"""Tighten each prefix separately, then intersect the integer boxes."""

from concurrent.futures import ThreadPoolExecutor
from .integral import (
    solver,
    Path,
    TemporaryDirectory,
    command,
    check_output,
    tables,
    HERE,
)
from .common import get


def code():
    s = solver()
    start = s.index("bool narrow(")
    end = s.index(" bool change=true;", start)
    middle = s.index(" int p=-1;", end)
    a = (
        s[:start]
        + """bool propagate(const vector<Row>& rows,Bounds &lo, Bounds &hi, int budget){
"""
        + s[end:middle]
        + """ return true;
}
"""
        + s[start:end]
        + """ if(!propagate(rows,lo,hi,budget))return false;
"""
        + s[middle : s.index("    for(wi=0;")]
    )
    a = (
        a.replace("Bounds lo{},hi{};hi.fill(limit-1);", "")
        .replace("Case&v,int limit){", "Case&v,int limit,Bounds lo, Bounds hi){")
        .replace("20000)throw", "12000)throw")
    )
    return (
        a.replace(
            "int main()",
            (HERE / "tight.inc").read_text()
            + (HERE / "domain.inc").read_text()
            + "\nint main()",
        )
        + " across(bound);}"
    )


def across(panel, budget):
    _, _, laws = tables()
    with TemporaryDirectory() as d:
        path = Path(d) / "narrow.cpp"
        path.write_text(code())
        exe = path.with_suffix("")
        command(["g++", "-O3", path, "-o", exe], check=True)

        def work(job):
            z, k = job
            width, ix = panel[str(z)]
            subset = ix[k::3]
            data = [[budget - z]]
            for costs, g in zip(laws, (width, subset)):
                data.extend([x + z * a, y + z * a, 0, *w] for x, y, a, *w in costs)
                data.append([len(g)])
                data.extend([r[0], len(r) - 2, *r[2:]] for r in g)
            raw = check_output(
                [exe], input="\n".join(" ".join(map(str, t)) for t in data), text=True
            )
            saved = [list(map(int, line.split())) for line in raw.splitlines()]
            nodes, cuts, dropw, dropix, touched = saved.pop()
            return dict(
                z=z,
                k=k,
                width=len(width),
                ix=len(subset),
                nodes=nodes,
                cuts=cuts,
                dropw=dropw,
                dropix=dropix,
                touched=touched,
                remaining=[[i, 3 * j + k, *v] for i, j, *v in saved],
            )

        with ThreadPoolExecutor(7) as pool:
            return list(pool.map(work, [(z, k) for k in range(3) for z in range(3, 6)]))


def run(times, inputs):
    return across(get("ceiling", inputs), 303)
