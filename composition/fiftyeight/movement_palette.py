"""Price simultaneous endpoint and interior constraints on short paths at 572."""

from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven import bothends as old
from ..fiftysix.tailguard import palettes

# Same branch traversal as LVII. Restrict the remaining triple list to
# realizable centers and require distinct representatives on both sides.
HALL = r"""
  if (limit & 32) {
    auto accept = [](auto&& self,int i, Bits *room, int *assigned, Bits &seen) -> bool {
      for (Bits o=room[i]&~seen; o; o&=o-1) {
          int j=low(o);
          if(seen&bit(j)) continue;
          seen|=bit(j);
          if(assigned[j]<0 || self(self,assigned[j],room,assigned,seen)) {
            assigned[j]=i;
            return true;
          }
      }
      return false;
    };
    int total=0;
    for(int k: {1,2}) {
      Bits w[64]={}, range=0;
      for(Bits o=avail;o;o&=o-1) {
        int i=low(o);
        if(D[i]!=k)continue;
        if(k==1)range |= w[i]=cand[i]>>(n+1-i);
        else if(deg[i]==1) {
          for(Bits p=cand[i];p;p&=p-1)
            w[i]|=bit(i+adj[i][0]+low(p)-n-1);
        } else {
          for(Bits p=cand[i];p;p&=p-1) {
            int u=low(p);
            for(Bits b=p&(p-1)&~bit(op[u]);b;b&=b-1)
              w[i]|=bit(i+u+low(b)-n-1);
          }
        }
        if(k==2)range|=w[i]&=available3;
        if(!w[i]){++losses[step];return;}
      }
      // Insert values by increasing price into the transversal matroid.
      Bits room[64]={};
      for(Bits o=avail;o;o&=o-1) {
        int i=low(o);
        for(Bits z=w[i];z;z&=z-1)room[low(z)]|=bit(i);
      }
      int assigned[64]; fill(assigned,assigned+64,-1);
      int due=k==1?ends:triples;
      for(;range&&due;range&=range-1) {
        int j=low(range);Bits seen=0;
        if(accept(accept,j,room,assigned,seen)) {
          --due;
          total+=n+1+j;
        }
      }
      if(due||total>money){++losses[step];return;}
    }
  }
"""


def program():
    source = (old.HERE / "_bothends.cpp").read_text()
    source = source.replace(
        "static Count debts[N];", "static Count debts[N], losses[N];"
    )
    source = source.replace(
        "  assert(mode && choices);", HALL + "  assert(mode && choices);"
    )
    source = source.replace(
        "    fill(debts, debts + N, 0);",
        r"""
    fill(losses,losses+N,0);
    int h;assert(scanf("%d",&h)==1);
    while(h--) {
        int x;assert(scanf("%d",&x)==1 && !used[x]);
        used[x]=true;
        available3&=~bit(x-n-1);
    }
    fill(debts,debts+N,0);
""",
    )
    return source.replace(
        "    fflush(stdout);",
        r"""
    for(int j=0;j<=m;++j)printf("%llu ",losses[j]);
    printf("\n");
    fflush(stdout);
""",
    )


def inventory(index):
    d, s = list(palettes(3))[index]
    E = [j + 1 for j, t in enumerate(d) if t == 1]
    I = [j + 1 for j, t in enumerate(d) if t == 2]
    choices = []
    for a, c in combinations(E, 2):
        for b in I:
            if a + b in s and b + c in s and a + b + c not in s:
                choices.append(((a, b, c), (a + b, b + c, a + b + c)))
    jobs = []
    for (x, a), (y, b) in combinations(choices, 2):
        if len(set(x + y)) != 6 or len(set(a + b)) != 6:
            continue
        r = [t if j not in x + y else 0 for j, t in enumerate(d, 1)]
        m = [v for v in s if v not in a + b]
        jobs.append([x, y, r, m, a + b])
    return len(choices), jobs


def run(times, inputs):
    census = [inventory(j) for j in range(9)]
    tasks = []
    for j in (7, 6):
        for a, b, d, s, w in census[j][1]:
            assert len(s) == 18 and max(w) < 98
            line = old.job(d, s, 46, 200000 if j == 7 else 20000)
            tasks.append([j, a, b, line + "6 " + " ".join(map(str, w)) + "\n"])
    with TemporaryDirectory() as d:
        path = Path(d) / "pal"
        cpp = path.with_suffix(".cpp")
        cpp.write_text(program())
        check_output(["g++", "-std=c++17", "-O3", cpp, "-o", path])
        raw = check_output([path], text=True, input="".join(q[-1] for q in tasks))
    data = list(old.parse(raw))
    result = []
    assert len(data) == 6 * len(tasks)
    for i, (j, a, b, _) in enumerate(tasks):
        (n, w, stop), dead, other, levels, debt, loss = data[i * 6 : i * 6 + 6]
        assert n == sum(levels) + stop
        result.append(
            [
                j,
                a,
                b,
                n,
                w,
                stop,
                sum(dead),
                sum(other),
                sum(debt),
                sum(loss),
                max(k for k, u in enumerate(levels) if u),
            ]
        )
    return {"counts": [[n, len(z)] for n, z in census], "runs": result}
