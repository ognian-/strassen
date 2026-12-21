"""Couple the even and odd *width* optima, including all possible blind stops."""

from subprocess import check_output

from ..twentyseven.domains import code
from .common import get
from .representations import TemporaryDirectory, compiled, swap, tables


def engine():
    s = (
        code()
        .replace("using Bounds=array<int,8>", "using Bounds=array<int,9>")
        .replace("idx[]={3,4", "idx[]={2,3,4")
    )
    j = s.index("using Bounds=")
    s = s[:j] + s[j:].replace("<8;", "<9;")
    # Odd is strictly below every blind stop. Even can itself be blind.
    s = s.replace("if (total[0] == total[1])", "if (false)").replace(
        "if (x < 8)\n      assert", "if (false)\n      assert"
    )
    s = s.replace("    d[0]++;", "    if(total[0]!=total[1])d[0]++;").replace(
        "    d[1]++;", "    if(total[0]!=total[1])d[1]++;"
    )
    # A common optimizer cannot have two distinct parity gaps.
    s = s.replace(
        " leaves=0;",
        """
     if(u.full[0]-u.full[1]<=v.full[0]-v.full[1])return;
     Row x=u.full-v.full,y=v.full-u.full;
     x[0]=x[1]=x[1]+1;y[0]=y[1]=y[0]+1;
     eq.push_back(x);eq.push_back(y);
     if(!propagate(eq,lo,hi,limit-1))return;
     Bounds lower=lo,upper=hi;
     leaves=0;""",
    )
    s = s.replace("if(d[0]-d[1]==c.full", "if(c.full[0]!=c.full[1]&&d[0]-d[1]==c.full")
    s = s.replace(
        'for(int i:idx)cout<<" "<<scale[i];',
        'for(int i:idx)cout<<" "<<scale[i];for(int i:lower)cout<<" "<<i;for(int i:upper)cout<<" "<<i;',
    )
    return s


def compute(exe, w, full, blind, i, budget):
    sets = [[r for r in full if r[0] == side and r[1] <= budget] for side in [1, 0]]
    sets[1] += [r for r in blind if r[1] <= budget]
    data = [[budget + 1]]
    for g in sets:
        data.extend(swap(r, i) for r in w)
        data.append([len(g)])
        data.extend([r[0], len(r) - 2, *r[2:]] for r in g)
    raw = check_output(
        [exe], input="\n".join(" ".join(map(str, r)) for r in data), text=True
    )
    lines = [list(map(int, r.split())) for r in raw.splitlines()]
    stats = lines.pop()
    return dict(
        edit=i,
        stats=stats,
        sizes=list(map(len, sets)),
        remaining=[[sets[0][j], sets[1][k], *r] for j, k, *r in lines],
    )


def run(times, inputs):
    w = tables()[2][0]
    with TemporaryDirectory() as d:
        exe = compiled(d, engine(), "both")
        return [
            compute(exe, w, r["post"], b, i, 100)
            for i, (r, b) in enumerate(
                zip(get("representations", inputs), get("boundary", inputs))
            )
            if i != 5
        ]
