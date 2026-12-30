"""Price the tail of an installed interrogation at a different deadline."""

from itertools import islice
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.stopaddress import games
from ..fiftyseven.choicesbase import normalized
from ..fiftysix._datescope import books, instance, replay

MAIN = r"""
vector<array<int,3>> old;
int touched,passed;
int install(B x,B u,int t,int i,int d){
  auto [k,a,b]=old[i];
  int r=tree.size();
  if(d==0||k<0||!u.any()){
    touched++;
    if(!ok(x,u,t))throw 1;
    passed++;
    return extra < 0 ? 0 : emit(x,u,t);
  }
  tree.push_back({});
  B Y=yes[k];
  assert((x-Y).any()&&(x&Y).any());
  int s=install((x-Y)|u,u-Y,t-1,a,d-1);
  int h=install((x&Y)|u,u&Y,t-1,b,d-1);
  tree[r]={k,s,h};
  return r;
}
void solve(){
 int h;
 cin>>h;
 old.resize(h);
 for(auto &[k,a,b]:old)cin>>k>>a>>b;
 int depth,t;
 while(cin>>depth>>t>>extra>>limit){
  calls=touched=passed=0;
  tracked=all;
  limited.clear();
  honest.clear(); game.clear(); tree.clear();
  int win=1;
  try {install(all,all,t,0,depth);}
  catch(int rejected){win=rejected?0:-1;tree.clear();}
  if (extra<0)tree.clear();
  cout<<depth<<" "<<t<<" "<<calls<<" "<<touched<<" "<<passed<<" "<<win<<" "<<tree.size()<<endl;
  for(auto a:tree)cout<<a[0]<<" "<<a[1]<<" "<<a[2]<<"\n";
 }
}
};
int main(){
 Service g; g.solve();
}
"""


def cases(exe, shape, A, V, T):
    rows, n = instance(V, A)
    z = 7 if n == 14 else 6
    parts = [f"{len(rows)} {n}"]
    for b, x in rows:
        parts.append(f"{x} {b}")
    parts.append(str(len(T)))
    parts.extend(f"{k} {a} {b}" for k, a, b in T)
    goals = (
        [(17, d, 3) for d in range(3, 11)]
        + [(16, d, 3) for d in (3, 4, 5)]
        + [(16, d, -1) for d in (2, 3, 4, 5)]
        + [(17, d, -1) for d in range(6, 11)]
        + [(18, d, m) for m in (-1, 3) for d in range(6, 12)]
        if n == 14
        else [(17, d, 3) for d in range(4, 12)]
        + [(16, d, 3) for d in (3, 4, 5)]
        + [(16, d, -1) for d in (2, 3, 4, 5)]
        + [(17, d, -1) for d in range(8, 12)]
    )
    for g, d, m in goals:
        parts.append(f"{d} {g - z} {m} 185000")
    stream = iter(
        check_output([str(exe)], input="\n".join(parts) + "\n", text=True).splitlines()
    )
    checks = []
    for g, d, m in goals:
        brief = list(map(int, next(stream).split()))
        T = [list(map(int, next(stream).split())) for _ in range(brief[-1])]
        check = []
        if T:
            book = books([z] * n, [z - 3] * n, 2)
            receipt = replay(V, A, T, book, 2)
            assert receipt[0] <= g
            check = [book, receipt]
        checks.append([g, brief, T, check, m])
    return [shape, checks]


def run(times=None, inputs=None):
    with TemporaryDirectory() as d:
        path = Path(d) / "protect"
        cpp = Path(__file__).with_name("_choicesheader.cpp")
        code = cpp.read_text().split("void solve()")[0] + MAIN
        check_output(
            [
                "g++",
                "-x",
                "c++",
                "-std=c++20",
                "-march=native",
                "-O2",
                "-I",
                str(cpp.parent),
                "-",
                "-o",
                str(path),
            ],
            input=code,
            text=True,
        )
        results = [cases(path, *z) for z in islice(games(), 2)]
    return normalized(results)
