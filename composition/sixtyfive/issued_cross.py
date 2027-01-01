"""Recombine purchases from wholly different projected pair repairs."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._write import emit
from .issued_third import CODE, read, stock

HEAD = r"""
 int u[256],v[256];
 int section(int p,int q,int r,int g){
    return (g>>13)+(bit(g,p)<<3)+(bit(g,q)<<4)+(bit(g,r)<<5);
 }
 void parse(){
    cin>>i>>j;
    int h[16];for(int &s:h)cin>>s;
    for(int k=1;k<256;k++){
       int z=countr_zero(unsigned(k));
       u[k]=u[k&(k-1)]^h[z];v[k]=v[k&(k-1)]^h[z+8];
    }
 }
 int H[64];
 void init(int p,int q,int r,int a,int b){
    int f=0;fill_n(H,64,-1);
    for(int k=0;k<64;k++)if(H[k]<0){
       H[k]=H[k^a]=H[k^b]=H[k^a^b]=f++;
    }
    assert(f==16);
    for(int k=0;k<256;k++){
       x[k]=H[section(p,q,r,u[k])];
       y[k]=H[section(p,q,r,v[k])];
    }
 }
"""

MAIN = r"""
 for(auto &e:E)e.parse();
 for(auto &g:G)g.read();
 int n;cin>>n;
 vector<int> L(n);vector<Word> W(n);
 for(int k=0;k<n;k++){
    cin>>L[k];
    W[k]=G[L[k]/16384].eval(L[k]%16384);
 }
 B visits=0;
 int calls=0;
 Word start[13]={};
 for(int h=0;h<13;h++)for(int i=0;i<14;i++)start[h][i]=orig[i][h];
 for(int p=0;p<13;p++)for(int q=p+1;q<13;q++)for(int r=q+1;r<13;r++){
    int before=trial;B base=visits;
    int V[128][70];
    for(int a=0;a<n;a++)for(int t=0;t<70;t++){
       Edge &e=E[t];
       V[a][t]=e.section(p,q,r,e.u[W[a][e.i]]^e.v[W[a][e.j]]);
    }
    for(int a=0;a<n;a++)for(int b=a+1;b<n;b++){
        calls++;
        bool ok=true;
        for(int t=0;t<70;t++)if(!V[a][t]||!V[b][t]||V[a][t]==V[b][t]){ok=false;break;}
        if(!ok)continue;
        trial++;
        for(int i=0;i<14;i++){
           first[i]=W[a][i]^W[b][i];
           for(int k=0;k<13;k++)if(k!=p && k!=q && k!=r)first[i]^=orig[i][k];
        }
        for(int t=0;t<70;t++)E[t].init(p,q,r,V[a][t],V[b][t]);
        for(int h=0;h<360;h++){
           auto &g=G[h];g.ans.clear();g.count=g.visits=0;
           Word A{};
           for(int t=0;t<2;t++)g.dfs(A,0,t<<13,t);
           visits+=g.visits;
           for(int s:g.ans){
              auto z=g.eval(s);
              if(z==start[p]||z==start[q]||z==start[r])continue;
              cout<<p<<" "<<q<<" "<<r<<" "<<L[a]<<" "<<L[b]<<" "<<h*16384+s<<"\n";
           }
        }
    }
    cout<<p<<" "<<q<<" "<<r<<" "<<trial-before<<" "<<visits-base<<"\n";
    if(q==p+1 && r==q+1)cerr<<p<<" "<<trial<<" "<<visits<<endl;
 }
}
"""


def run():
    data = read("issued_tail", 64)["data"]
    L = sorted({x for t in data for x in t["changes"][2:]})
    src = (
        CODE[: CODE.index(" void init(Word")]
        + HEAD
        + CODE[
            CODE.index(" bool compute") : CODE.index(" for(auto &e:E){\n    cin>>e.i")
        ]
        + MAIN
    )
    s = stock() + " ".join(map(str, [len(L), *L])) + "\n"
    with TemporaryDirectory() as d:
        path = Path(d) / "cross"
        check_output(
            ["g++", "-x", "c++", "-", "-std=c++20", "-O3", "-march=native", "-o", path],
            text=True,
            input=src,
        )
        result = check_output([path], text=True, input=s)
    found = set()
    work = []
    hits = 0
    for line in result.splitlines():
        p, q, r, *V = map(int, line.split())
        if len(V) == 2:
            work.append([p, q, r, *V])
        else:
            assert len(V) == 3
            found.add((p, q, r, *sorted(V)))
            hits += 1
    assert len(work) == 286
    old = set()
    for j, r, n, V in read("issued_third", 65)["inventory"]:
        p, q, u, v = data[j]["changes"]
        for c in V:
            old.add((*sorted((p, q, r)), *sorted((u, v, c))))
    assert old <= found
    return {
        "size": len(L),
        "work": work,
        "hits": hits,
        "known": len(old),
        "all": sorted(found),
    }


if __name__ == "__main__":
    emit(run)
