"""Intersect necessary width and IX cones on the *same* remaining counts."""

from pathlib import Path
from subprocess import check_output, run as command
from tempfile import TemporaryDirectory
from .representations import source, get, XXIV, row, batch, costs


def program():
    code = source(False)
    code = (
        code.replace("[128]", "[256]")
        .replace("<= 128", "<= 256")
        .replace(
            "void lower(vector<int> p)",
            """
    vector<vector<Row>> bank;
    int selected=-1, joint=200, paired=0, wi=-1;
    vector<int> best;
    int picked;
    void lower(vector<int> p)""",
        )
    )
    key = "    attempts[side]++;"
    assert code.count(key) == 1
    code = code.replace(
        key,
        key
        + """
    if(selected>=0){
        if(side==selected){
            for(auto& d:eq)d[0]=d[1]=d[side];
            bank.push_back(eq);
        }
        continue;
    }""",
    )
    code = (
        code[: code.index("    if (n < bound[side]) {")]
        + """
    if(n>=joint)continue;
    int orig=eq.size();
    for(int k=0;k<int(bank.size()) && n<joint;k++){
        eq.resize(orig);
        eq.insert(eq.end(),bank[k].begin(),bank[k].end());
        paired++;
        int w=max(n,combine(eq,side));
        if(w<joint){
           joint=w;
           best=p;
           picked=side;
           wi=k;
        }
    }
  }
}

int main(){
  int n;
  cin>>n;
  for(int mode=0;mode<2;mode++){
    for(auto &r:cost)for(auto &c:r)for(auto &v:c)cin>>v;
    assert(cin);
    if(!mode){
       for(int a=0;a<n;a++){
          int b;cin>>selected>>b;
          vector<int> p(8);for(int &x:p)cin>>x;
          lower(p);
       }
       assert(int(bank.size())==n);
    }
  }
  selected=-1;
  attempts[0]=attempts[1]=0;
"""
        + code[
            code.index("  vector<int> p{0, 1, 2") : code.index(
                "  for (int i = 0; i < 2; i++) {\n    if(width)"
            )
        ]
        + """
  assert(attempts[0]==403200 && attempts[1]==403200);
  cout<<joint<<" "<<paired<<" "<<wi<<" "<<picked;
  for(int i:best)cout<<" "<<i;
  cout<<endl;
}
"""
    )
    # blind() caches bills and must use the current law
    return (
        code.replace("static bool seen[1024];", "")
        .replace("static Row tab[1024];", "")
        .replace(
            "Row blind(int mask)", "bool seen[1024];Row tab[1024];Row blind(int mask)"
        )
        .replace(
            "selected=-1;\n  attempts",
            "selected=-1; fill(seen,seen+1024,false);\n  attempts",
        )
    )


def run(times, inputs):
    panel = get("common_order", XXIV)["compact"]
    info = batch([row(i) for i in range(256)] + [panel["extra"]])
    table = list(costs([*info[:3], info[2]]))
    ix = list(costs(info))
    orders = get("representations", inputs)["after"]
    result = []
    with TemporaryDirectory() as d:
        path = Path(d) / "coupled.cpp"
        path.write_text(program())
        exe = path.with_suffix("")
        command(["g++", "-O3", "-std=c++17", path, "-o", exe], check=True)
        for z in range(3, 6):

            def convert(t):
                return [[a + z * c, b + z * c, 0, *v] for a, b, c, *v in t]

            data = [[len(orders)], *convert(table), *orders, *convert(ix)]
            raw = check_output(
                [exe], input="\n".join(" ".join(map(str, r)) for r in data), text=True
            )
            result.append(list(map(int, raw.split())))
    return dict(
        results=result,
        lower=max(199, 128 + min(i + 3 + r[0] for i, r in enumerate(result))),
    )
