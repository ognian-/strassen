"""Post hoc. Apply the integral interval proof directly to a larger sublevel."""

from .coupled import (
    program,
    Path,
    TemporaryDirectory,
    command,
    check_output,
    tables,
    HERE,
)
from .representations import scan


def solver():
    s = program()
    a = s.index("int solvepair(")
    src = (HERE / "boxes_count.inc").read_text()
    src = src.replace("++leaves;", "if(++leaves>20000)throw 1;")
    src = src.replace("void resolve(", "int wi,vi;long long work,tests;void resolve(")
    src = src.replace(
        'cout<<leaves<<" "<<cuts;', 'cout<<wi<<" "<<vi<<" "<<leaves<<" "<<cuts;'
    )
    src = src.replace(' cout<<leaves<<" "<<cuts<<"\\n";', " work+=leaves;tests+=cuts;")
    return (
        s[:a]
        + src
        + "\n"
        + s[s.index("int main()") : s.index(" int i=0;\n for(auto &u:sides")]
        + """
    for(wi=0;wi<(int)sides[0].size();wi++)for(vi=0;vi<(int)sides[1].size();vi++){
       try{resolve(sides[0][wi],sides[1][vi],bound);}
       catch(int){cout<<wi<<" "<<vi<<" -1"<<endl;}
    }
    cout<<work<<" "<<tests<<endl;
}"""
    )


def explore(times, inputs, limit, code):
    panel = scan(times, inputs, limit)
    _, _, laws = tables()
    out = []
    with TemporaryDirectory() as d:
        path = Path(d) / "narrow.cpp"
        path.write_text(code)
        exe = path.with_suffix("")
        command(["g++", "-O3", path, "-o", exe], check=True)
        for z, (width, ix) in panel["orders"].items():
            data = [[limit]]
            for costs, g in zip(laws, (width, ix)):
                data.extend([x + z * a, y + z * a, 0, *w] for x, y, a, *w in costs)
                data.append([len(g)])
                data.extend([r[0], len(r) - 2, *r[2:]] for r in g)
            raw = check_output(
                [exe], input="\n".join(" ".join(map(str, t)) for t in data), text=True
            )
            saved = [list(map(int, line.split())) for line in raw.splitlines()]
            nodes, cuts = saved.pop()
            out.append(
                dict(
                    z=z,
                    width=len(width),
                    ix=len(ix),
                    nodes=nodes,
                    cuts=cuts,
                    remaining=[[width[i], ix[j], v] for i, j, *v in saved],
                )
            )
    return out


def run(times, inputs):
    return explore(times, inputs, 169, solver())
