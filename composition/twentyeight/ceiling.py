"""Additional necessary test. Blind orders must beat every one-step completion."""

from .representations import TemporaryDirectory, compiled, prefix, scan, tables


def blind_source(bound):
    s = prefix(False, bound)
    s = s.replace("if (total[0] == total[1])", "if (total[0] != total[1])")
    s = s.replace(" + (a == 0 && p[i] < 8)", "").replace("d[8] + 1", "d[8]")
    s = s.replace("d[0]++;", "").replace("d[1]++;", "")
    s = s.replace("    attempts[side]++;", "    if(side)continue;")
    s = s.replace(
        "  vector<Row> eq = stops;",
        """
  for(int x=0;x<10;x++)if(!(mask>>x&1)&&!(x>=8&&(mask&800))){
    auto q=p;q.push_back(x);
    stops.push_back(total-bill(0,q,0,-1));
  }
  vector<Row> eq = stops;""",
    )
    return (
        s[: s.index("  vector<int> p{0")]
        + """
  auto visit=[&](auto &self,vector<int> p,int m)->void{
     if((m&255)==255)return;
     lower(p);
     for(int i=0;i<10;i++)if(!(m>>i&1)&&!(i>=8&&(m&800))){
        p.push_back(i);self(self,p,m|(1<<i));p.pop_back();
     }
  };
  visit(visit,{},0);
}"""
    )


def run(times, inputs):
    w = tables()[2][0]
    with TemporaryDirectory() as d:
        exe = compiled(d, blind_source(101), "blind")
        from concurrent.futures import ThreadPoolExecutor

        with ThreadPoolExecutor(2) as pool:
            return list(pool.map(lambda i: scan(exe, i, w, True), range(8)))
