"""Verify the extra unpaired OR along with the exact service, on the two outsider lists."""

from collections import Counter
from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.stalerows import catches, groups, roots
from ..fiftyseven.choicesbase import normalized, past

MAIN = r"""
int main(){
 int n;
 while(cin>>n){
   Game<3> game(n,4,12);
   game.once=false;
   Bits<3> u;
   for(int i=0;i<n;++i){int b;cin>>b;if(b)u.set(i);}
   Game<3>::State s={game.all,u,0};
   int t=9;
   while(!game.ok(s,t))++t;
   assert(t<=14);
   game.emit(s,t);
   cout<<t<<" "<<game.calls<<" "<<game.tree.size()<<endl;
   for(auto [k,l,r]:game.tree)cout<<k<<" "<<l<<" "<<r<<"\n";
 }
}
"""


def jobs():
    words = past(54, "hubreads")["masks"]
    for axis in range(4):
        for k, posting, reply in product((axis ^ 2, axis ^ 3), range(1, 16), range(2)):
            G = catches(posting, 15 ^ (1 << axis))
            if not G:
                continue
            rows = []
            for w, q, m in words:
                g = groups(w)
                if g in G:
                    b = (g >> k) & 1
                    assert q < 2
                    rows.append([w, q + 2 * b, int(b == reply)])
            yield [axis, k, posting, reply], rows


def run(times=None, inputs=None):
    parts = []
    tests = list(jobs())
    for _, rows in tests:
        parts.append(str(len(rows)))
        parts.extend(f"{w} {1 << q}" for w, q, t in rows)
        parts.append(" ".join(str(t) for w, q, t in rows))
    with TemporaryDirectory() as d:
        path = Path(d) / "known"
        src = Path(__file__).parents[1] / "fiftyfour"
        code = (src / "askdates.cpp").read_text().split("int main()")[0] + MAIN
        check_output(
            [
                "g++",
                "-x",
                "c++",
                "-std=c++20",
                "-O1",
                "-I",
                str(src),
                "-o",
                str(path),
                "-",
            ],
            input=code,
            text=True,
        )
        stream = iter(
            check_output(
                [str(path)], input="\n".join(parts) + "\n", text=True
            ).splitlines()
        )
    output = []
    for key, rows in tests:
        d, c, n = map(int, next(stream).split())
        T = [list(map(int, next(stream).split())) for _ in range(n)]
        count = peak = 0
        for w, q, t in rows:
            for err in range(1 + d * t):
                i = p = 0
                while T[p][0] >= 0:
                    i += 1
                    j, a, b = T[p]
                    p = b if ((w >> j) & 1) ^ (err == i) else a
                assert T[p][1] == q and i <= d
                count += 1
                peak = max(peak, i)
        output.append([key, len(rows), d, c, count, peak, T])
    assert not list(stream)
    raw = {(x, u): d for x, u, d, c in past(55, "stalerows")["raw"][394:788]}
    control = []
    for j in range(4):
        S = 15 ^ (1 << j)
        marks = tuple(int(i == j ^ 1) for i in range(4))
        control.append(max(raw[z] for z in roots(S, marks, True)))
    hard = {}
    for row in output:
        key = tuple(row[0][:2])
        if key not in hard or row[2] > hard[key][2]:
            hard[key] = row
    return normalized(
        {
            "control": control,
            "lower": list(hard.values()),
            "roots": [row[:6] for row in output],
            "depth": sorted(Counter(row[2] for row in output).items()),
        }
    )
