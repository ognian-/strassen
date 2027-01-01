"""One fixed slot through scalar 9 and its simultaneously transformed mates."""

import subprocess
import tempfile
from pathlib import Path

from ..sixtyone import horizons_edge as E
from ._write import emit

MORE = r"""
                int b=&row-&cases[0];
                Word sig=trace(s,i,j,z);
                int seen[10]={};
                for(Word v=live;v;v^=Word(1)<<lead(v)){
                    int g=lead(v);
                    bins[b][g][s].push_back({i,j,z,sig});
                }
            }
        }
    }
    for(int b=0;b<10;b++) for(int g=0;g<(int)cases[b].lists.size();g++){
        auto &d=cases[b].lists[g];
        if(!d.ask)continue;
        int nsol=0;
        int l0,l1,ask[16]={};
        cin>>l0>>l1;
        for(int i=1;i<=15;i++)cin>>ask[i];
        auto &stock=bins[b][g];
        int smallest=0, size=1<<26;
        for(int i=1;i<=15;i++)if(ask[i]==1&&popcount(U(9&i))%2){
            if((int)stock[i].size()<size){smallest=i;size=stock[i].size();}
        }
        if(!smallest)for(int i=1;i<=15;i++)if(ask[i]&&popcount(U(9&i))%2){
            if((int)stock[i].size()<size){smallest=i;size=stock[i].size();}
        }
        Sheet X{};
        for(int i=1;i<=15;i++)if(ask[i]&&i!=smallest)
            for(auto& c:stock[i])X.add(c.sig);
        int feasible=0;
        if(ask[smallest]==1) {
          for(auto& c:stock[smallest])if(!X.reduce(c.sig^d.goal))feasible++;
        }else feasible=size;
        cout<<b<<" "<<g<<" "<<smallest<<" "<<size<<" "<<feasible<<" ";
        int tries=0,viable=0,tested=0;
        Entry ex{};
        for(auto& c:stock[smallest]){
            if(ask[smallest]==1&&X.reduce(c.sig^d.goal))continue;
            tries++;
            Sheet Y{};
            bool bad=false;
            for(int i=1;i<=15;i++)if(ask[i]>(i==smallest)){
                bool any=false;
                for(auto& h:stock[i]){
                    if(popcount(U(9&i))%2) {
                        auto cup=[&](int a,int b){
                            U u=a&15, v=(b>>4)&15;
                            return popcount((u^((u&1)<<2))&v)&1;
                        };
                        int want=cup(c.i,h.i)+2*cup(h.i,c.i);
                        if (!(cross[c.j][h.j] & centerbits(l0,l1,c.z,h.z,want))) continue;
                    }
                    Y.add(h.sig);any=true;
                }
                if(!any){bad=true;break;}
            }
            if(!bad&&!Y.reduce(c.sig^d.goal)){viable++;ex=c;break;}
        }
        cout<<tries<<" "<<viable<<" "<<ex.i<<" "<<ex.j<<" "<<ex.z<<endl;
    }
}
"""


PRE = r"""
struct Entry{int i,j,z;Word sig;};
vector<Entry> bins[10][128][16];
int cross[160][160];
int gram(U u,U v){
    return popcount(u&v)%2;
}
int centerbits(int l,int m,int a,int b,int want){
    auto code=[&](int z){
        int u=0,v=0;
        for(int i=0;i<4;i++,z/=5){
            if(i!=0 && i!=3) continue;
            auto [s,t,d]=center[z%5];
            if(i==m&&m!=l){s<<=1;t<<=1;}
            u|=s;v|=t;
        }
        return pair<int,int>{u,v};
    };
    auto [x,y]=code(a);auto [u,v]=code(b);
    if(l!=m||l==1||l==2)return 1<<(want^gram(x,v)^(2*gram(u,y)));
    int mask=0;
    for(int i=1;i<=3;i++)for(int j=1;j<=3;j++)if(i!=j){
        auto f=[&](int q){
            return (q&1?i:0)^(q&2?j:0);
        };
        int w=0;
        for(int k=0;k<4;k++)if(gram(i,k)==int(v&1)&&gram(j,k)==int(v>>1))w=k;
        mask|=1<<(want^gram(x,w)^(2*gram(f(u),y)));
    }
    return mask;
}
void install(){
    for(U i=1;i<8;i++)for(U j=1;j<8;j++)if(i!=j)for(U k=1;k<8;k++)if(k!=i&&k!=j&&k!=(i^j)){
        U m[]={i,j,k},rev[3]={};
        for(int a=0;a<3;a++)for(int x=0;x<8;x++)
            if((gram(x,i)+2*gram(x,j)+4*gram(x,k))==(1<<a))rev[a]=x;
        auto move=[&](U x,U* B){
            U y=0;
            for(int r=0;r<3;r++)for(int h=0;h<3;h++)if(B[r]>>h&1)y^=((x>>(2*r))&3)<<(2*h);
            return y;
        };
        for(int q=0;q<int(ext.size());q++){
            auto [u,v,d]=ext[q];u=move(u,m);v=move(v,rev);
            for(int a=0;a<int(ext.size());a++){
                auto [x,y,h]=ext[a];
                cross[a][q]|=1<<(gram(x,v)+2*gram(u,y));
            }
        }
    }
}
"""


def run():
    tables, data = E.menus()
    prior = E.base.old(62, "horizons_slots")["plans"]
    keep = {(a, b) for a, b, v in prior if v != "individual"}
    # Zero an inactive ledger at input, preserving all row offsets.
    args = data.splitlines()
    blanks = [i for i, v in enumerate(args) if v == "3 -1 0 0"]
    j = blanks[-1] + 1
    selected = []
    for b, (leaves, rows) in enumerate(tables.items()):
        assert int(args[j]) == len(rows)
        j += 1
        for g, z in enumerate(rows):
            if (b, g) not in keep:
                old = args[j].split()
                old[2] = "0"
                args[j] = " ".join(old)
            else:
                selected.append(" ".join(map(str, [*leaves, *z])))
                assert E.base.slack(3, leaves, z)[0][9] == 0
            j += 1
        j += 1
    assert len(keep) == len(selected) == 54 and j == len(args)
    source = Path(E.__file__).with_suffix(".cpp")
    prog = (
        source.read_text()
        .split("if(!row.example[0])")[0]
        .replace("int main(){", PRE + "int main(){")
        .replace("int t,k,n,p;", "install();int t,k,n,p;")
        + MORE
    )
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "probe"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-xc++",
                "-I",
                str(source.parent),
                "-O3",
                "-",
                "-o",
                str(path),
            ],
            check=True,
            text=True,
            input=prog,
        )
        records = subprocess.run(
            [str(path)],
            input="\n".join(args + selected) + "\n",
            text=True,
            check=True,
            capture_output=True,
        ).stdout
    rows = [list(map(int, q.split())) for q in records.splitlines()]
    assert {(q[0], q[1]) for q in rows} == keep
    return {"studies": rows, "counts": [list(map(int, q.split())) for q in selected]}


if __name__ == "__main__":
    emit(run)
