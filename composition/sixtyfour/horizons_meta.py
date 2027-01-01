"""Fix two actual scalar-nine slots before rebuilding every mate span."""

import subprocess
import tempfile
from pathlib import Path

from ..sixtythree import horizons_meta as P
from ._write import emit

PRE = r"""
struct Entry{int i,j,z;Word sig;};
vector<Entry> bins[10][128][16];
struct Point{U u,v;};
int gram(U u,U v){return popcount(u&v)%2;}
int cross(Point x,Point y){return gram(x.u,y.v)+2*gram(y.u,x.v);}
Point base(int i){
    U u=i%16;
    return {u^((u&1)<<2),U(i>>4)};
}
vector<Point> Y[160],Z[625];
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
            auto [u,v,d]=ext[q];Y[q].push_back({move(u,m),move(v,rev)});
        }
    }
    for(auto &L:Y){
        vector<Point> H;
        for(auto v:L){
            bool seen=false;for(auto u:H)if(u.u==v.u&&u.v==v.v){seen=true;break;}
            if(!seen)H.push_back(v);
        }
        L=H;
    }
}
void place(int l,int m,const vector<int>& codes){
    for(auto c:codes){
        U u=0,v=0;
        int z=c;
        for(int i=0;i<4;i++,z/=5){
            if(i!=0 && i!=3) continue;
            auto [s,t,d]=center[z%5];
            if(i==m&&m!=l){s<<=1;t<<=1;}
            u|=s;v|=t;
        }
        Z[c].clear();
        if(l!=m||l==1||l==2){Z[c].push_back({u,v});continue;}
        for(U i=1;i<=3;i++)for(U j=1;j<=3;j++)if(i!=j){
            U f=(u&1?i:0)^(u&2?j:0);
            for(U w=0;w<4;w++)if(gram(i,w)==int(v&1)&&gram(j,w)==int(v>>1))Z[c].push_back({f,w});
        }
    }
}
"""
WORK = r"""
        int s,a,b0,c;cin>>s>>a>>b0>>c;
        place(l0,l1,cases[b].codes);
        Entry A{a,b0,c,trace(s,a,b0,c)};
        bool present=false;
        for(auto h:stock[s])if(h.i==a&&h.j==b0&&h.z==c)present=true;
        assert(present);
        ask[s]--;
        vector<int> labels;
        for(int i=1;i<=15;i++)if(ask[i]&&popcount(U(9&i))%2)labels.push_back(i);
        sort(labels.begin(),labels.end(),[&](int i,int j){return make_pair(stock[i].size(),i)<make_pair(stock[j].size(),j);});
        int t=labels[0];ask[t]--;
        Sheet relaxed{};
        for(int i=1;i<=15;i++)if(ask[i])for(auto h:stock[i])relaxed.add(h.sig);
        int tries=0,passed=0,done=0,top=0,pre=0;
        Point y0=Y[A.j][0],z0=Z[A.z][0];
        vector<int> save;
        for(auto B:stock[t]){
            Word want=A.sig^B.sig^d.goal;
            if(relaxed.reduce(want))continue;
            pre++;
            for(auto y1:Y[B.j])for(auto z1:Z[B.z]){
                if(cross(y0,y1)^cross(z0,z1)^cross(base(A.i),base(B.i)))continue;
                tries++;
                int extbits[160]={},cent[625]={};
                for(int q=0;q<(int)ext.size();q++)for(auto u:Y[q])extbits[q]|=1<<(cross(y0,u)+4*cross(y1,u));
                for(auto q:cases[b].codes)for(auto u:Z[q])cent[q]|=1<<(cross(z0,u)+4*cross(z1,u));
                int table[256]={};
                for(int i=0;i<256;i++)table[i]=cross(base(A.i),base(i))+4*cross(base(B.i),base(i));
                auto allow=[&](Entry h){
                    for(int e=cent[h.z];e;e&=e-1)if((extbits[h.j]>>(table[h.i]^countr_zero(U(e))))&1)return true;
                    return false;
                };
                Sheet W{};
                vector<int> out={B.i,B.j,B.z,(int)y1.u,(int)y1.v,(int)z1.u,(int)z1.v};
                bool any=true;
                for(int i=1;i<16;i++)if(ask[i]){
                    bool active=popcount(U(i&9))%2;
                    bool seen=false;
                    for(auto h:stock[i]){
                        if(active&&!allow(h))continue;
                        W.add(h.sig);
                        seen=true;
                    }
                    if(!seen){any=false;break;}
                }
                top=max(top,W.rank);
                if(any){
                    passed++;
                    if(!W.reduce(want)){
                        done=1;
                        out.push_back(W.rank);
                        save=out;
                        goto finish;
                    }
                }
                if(tries>=16)goto finish;
            }
        }
        finish:
        cout<<b<<" "<<g<<" "<<s<<" "<<a<<" "<<b0<<" "<<c<<" "<<t<<" "<<stock[t].size()<<" "<<pre<<" "<<tries<<" "<<passed<<" "<<done<<" "<<top;
        for(auto v:save)cout<<" "<<v;
        cout<<endl;
    }
}
"""


def run():
    tables, data = P.E.menus()
    prior = P.E.base.old(63, "horizons_meta")["studies"]
    keep = {(b, g): [s, *t] for b, g, s, _, _, _, ok, *t in prior if ok}
    assert len(keep) == 42
    args = data.splitlines()
    j = max(i for i, v in enumerate(args) if v == "3 -1 0 0") + 1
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
                selected.append(" ".join(map(str, [*leaves, *z, *keep[b, g]])))
            j += 1
        j += 1
    source = Path(P.E.__file__).with_suffix(".cpp")
    prog = (
        source.read_text()
        .split("if(!row.example[0])")[0]
        .replace("int main(){", PRE + "int main(){")
        .replace("int t,k,n,p;", "install();int t,k,n,p;")
        + P.MORE.split("int smallest=")[0]
        + WORK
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
            input=prog,
            text=True,
        )
        print("compiled", flush=True)
        records = subprocess.run(
            [str(path)],
            input="\n".join(args + selected) + "\n",
            text=True,
            check=True,
            capture_output=True,
        ).stdout
    rows = [list(map(int, q.split())) for q in records.splitlines()]
    assert {(q[0], q[1]) for q in rows} == set(keep)
    print(sum(x[11] for x in rows), flush=True)
    return {"pairs": rows, "counts": [list(map(int, q.split())) for q in selected]}


if __name__ == "__main__":
    emit(run)
