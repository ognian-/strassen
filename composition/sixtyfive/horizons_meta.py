"""Simultaneous contact with two fixed products, exact multiplicity in affine quotients."""

import subprocess
import tempfile
from pathlib import Path

from ..sixtyfour import horizons_meta as Q
from ._write import emit

PRE = (
    Q.PRE
    + r"""
#include <map>

#include <set>
#include <numeric>
// Return a linear quotient coordinate, even when pivots have gaps.
Word quotient(const Sheet &D,Word x){
    Word out=0;
    while(x){
        int i=lead(x);
        if(D.base[i])x^=D.base[i];
        else {Word bit=Word(1)<<i;x^=bit;out^=bit;}
    }
    return out;
}
struct Cloud {
    vector<Word> words[16];
    int m[16]={};
    Word goal=0;
    int tests=0,work=0,fail=0,rounds=0;
    void clean(){
        for(auto& L:words){
            sort(L.begin(),L.end());L.erase(unique(L.begin(),L.end()),L.end());
        }
    }
    Sheet complement(int mask, Word& delta)const{
        Sheet T{};
        for(int i=1;i<16;++i)if(m[i]&&!(mask>>i&1)){
            if(m[i]%2)delta^=words[i][0];
            for(Word x:words[i])T.add(x^words[i][0]);
        }
        return T;
    }
    bool check(int mask){
        Word delta=goal;
        Sheet T=complement(mask,delta);
        delta=quotient(T,delta);
        vector<Word> options[16],index[16];
        vector<int> left,right,seq;
        for(int i=1;i<16;++i)if(m[i]&&(mask>>i&1)){
            for(Word x:words[i])index[i].push_back(quotient(T,x));
            auto& L=options[i];L=index[i];sort(L.begin(),L.end());
            L.erase(unique(L.begin(),L.end()),L.end());
            if(L.size()==1){if(m[i]%2)delta^=L[0];}
            else for(int j=0;j<m[i];++j)seq.push_back(i);
        }
        sort(seq.begin(),seq.end(),[&](int i,int j){return options[i].size()>options[j].size();});
        int a=1,b=1;
        for(int i:seq){
            if(a<=b){left.push_back(i);a*=options[i].size();}
            else {right.push_back(i);b*=options[i].size();}
            if(a+b>30000)return true;
        }
        tests++;work+=a+b;
        auto list=[&](const vector<int>& orders,int count,Word offset){
            vector<pair<Word,int>> V;
            for(int j=0;j<count;j++){
                Word x=offset;int z=j;
                for(int i:orders){x^=options[i][z%options[i].size()];z/=options[i].size();}
                V.emplace_back(x,j);
            }
            sort(V.begin(),V.end());return V;
        };
        auto L=list(left,a,delta),R=list(right,b,0);
        vector<bool> seen[16];
        for(int i:seq)seen[i].resize(options[i].size());
        auto touch=[&](const vector<int>& orders,int z){
            for(int i:orders){seen[i][z%options[i].size()]=true;z/=options[i].size();}
        };
        bool ok=false;
        for(int i=0,j=0;i<a&&j<b;){
            if(L[i].first<R[j].first)i++;
            else if(L[i].first>R[j].first)j++;
            else{
                Word k=L[i].first;ok=true;
                while(i<a&&L[i].first==k)touch(left,L[i++].second);
                while(j<b&&R[j].first==k)touch(right,R[j++].second);
            }
        }
        if(!ok){fail=mask;return false;}
        for(int i=1;i<16;i++)if(!seen[i].empty()){
            int k=0,t=0;
            for(Word x:index[i]){
                auto &M=options[i];
                if(seen[i][lower_bound(M.begin(),M.end(),x)-M.begin()])words[i][k++]=words[i][t];
                t++;
            }
            words[i].resize(k);
        }
        return true;
    }
    int size()const{
        int z=0;for(int i=1;i<16;i++)if(m[i])z+=words[i].size();
        return z;
    }
    bool reduce(){
        clean();
        for(int i=1;i<16;i++)if(m[i]&&words[i].empty())return false;
        int all=0;
        for(int i=1;i<16;i++)if(m[i])all|=1<<i;
        vector<int> masks={0};
        for(int i=1;i<16;i++)if(m[i])masks.push_back(1<<i);
        for(int u=1;u<16;u++){
            int y=0;
            for(int i=1;i<16;i++)if(gram(i,u))y|=1<<i;
            masks.push_back(all&y);
        }
        for(int pass=0;pass<4;++pass){
            int before=size();rounds++;
            for(int h:masks)if(!check(h))return false;
            if(size()==before)break;
        }
        return true;
    }
};
"""
)

START = Q.WORK.split("        Sheet relaxed")[0]

WORK = r"""
        Point y0=Y[A.j][0],z0=Z[A.z][0];
        Cloud C;
        C.goal=A.sig^d.goal;
        int af[160]={},ac[625]={};
        for(int q=0;q<int(ext.size());q++)for(auto u:Y[q])af[q]|=1<<cross(y0,u);
        for(auto q:cases[b].codes)for(auto u:Z[q])ac[q]|=1<<cross(z0,u);
        for(int i=1;i<16;i++){
            int y=0;
            C.m[i]=ask[i]+int(i==t);
            if(!C.m[i])continue;
            for(auto H:stock[i]){
                bool active=gram(9,i), eligible=!active;
                int x=cross(base(A.i),base(H.i));
                for(int p=0;p<4;p++)if((af[H.j]>>p&1)&&(ac[H.z]>>(p^x)&1))eligible=true;
                if(!eligible)continue;
                stock[i][y++]=H;
                C.words[i].push_back(H.sig);
            }
            stock[i].resize(y);
        }
        C.clean();int n0=C.size();
        bool alive=C.reduce();
        cout<<b<<" "<<g<<" "<<s<<" "<<t<<" "<<alive<<" "<<C.fail<<" "<<n0<<" "<<C.size()<<" "<<C.tests<<" "<<C.work;

        if(!alive){cout<<endl;continue;}
        for(int i=1;i<16;i++){
            int n=0;
            auto& L=C.words[i];
            for(auto H:stock[i])if(binary_search(L.begin(),L.end(),H.sig))stock[i][n++]=H;
            stock[i].resize(n);
        }
        int tried=0,passed=0,success=0,first=0;
        vector<int> save;
        Cloud sol;vector<int> representatives[16];
        set<vector<int>> seen;
        for(auto B:stock[t]){
            for(auto y1:Y[B.j])for(auto z1:Z[B.z]){
                if(cross(y0,y1)^cross(z0,z1)^cross(base(A.i),base(B.i)))continue;
                tried++;
                int extbits[160]={},cent[625]={};
                for(int q=0;q<int(ext.size());q++)for(auto u:Y[q])extbits[q]|=1<<(cross(y0,u)+4*cross(y1,u));
                for(auto q:cases[b].codes)for(auto u:Z[q])cent[q]|=1<<(cross(z0,u)+4*cross(z1,u));
                vector<int> key{B.i,int(B.sig>>64),int(B.sig>>96)};
                for(int q=0;q<int(ext.size());q++)key.push_back(extbits[q]);
                for(auto q:cases[b].codes)key.push_back(cent[q]);
                if(!seen.insert(key).second)continue;

                int table[256]={};
                for(int i=0;i<256;i++)table[i]=cross(base(A.i),base(i))+4*cross(base(B.i),base(i));
                auto allow=[&](Entry h){
                    for(int e=cent[h.z];e;e&=e-1)if((extbits[h.j]>>(table[h.i]^countr_zero(U(e))))&1)return true;
                    return false;
                };
                Cloud R;
                R.goal=C.goal^B.sig;
                bool ok=true;
                for(int i=1;i<=15;i++)if(ask[i]){
                    R.m[i]=ask[i];
                    if(!gram(9,i))R.words[i]=C.words[i];
                    else for(auto h:stock[i])if(allow(h))R.words[i].push_back(h.sig);
                    if(R.words[i].empty()){ok=false;break;}
                }
                if(!ok)continue;
                passed++;
                if(!R.reduce())continue;
                success++;
                save={B.i,B.j,B.z,(int)y1.u,(int)y1.v,(int)z1.u,(int)z1.v};
                for(int i=1;i<=15;i++)if(ask[i]){
                    auto& L=R.words[i];auto& V=representatives[i];V.resize(L.size(),-1);
                    for(auto h:stock[i]){
                        if(gram(i,9)&&!allow(h))continue;
                        auto it=lower_bound(L.begin(),L.end(),h.sig);
                        if(it==L.end()||*it!=h.sig)continue;
                        auto& v=V[it-L.begin()];
                        if(v<0)v=h.i+(h.j<<8)+(h.z<<16);
                    }
                    assert(*min_element(V.begin(),V.end())>=0);
                }
                sol=move(R);
                goto ended;
            }
        }
        ended:
        cout<<" "<<tried<<" "<<seen.size()<<" "<<passed<<" "<<success;
        if(success){
            for(int x:save)cout<<" "<<x;
            cout<<" "<<Half(sol.goal)<<" "<<Half(sol.goal>>64);
            for(int i=1;i<16;i++){
                cout<<" "<<sol.m[i]<<" "<<sol.words[i].size();
                for(int v:representatives[i])cout<<" "<<v;
            }
        }
        cout<<endl;
    }
}
"""


def run():
    old = Q.P.E.base.old(64, "horizons_meta")
    keep = {(q[0], q[1]): q for q in old["pairs"]}
    tables, data = Q.P.E.menus()
    args = data.splitlines()
    j = max(i for i, v in enumerate(args) if v == "3 -1 0 0") + 1
    selected = []
    for b, (leaves, rows) in enumerate(tables.items()):
        assert int(args[j]) == len(rows)
        j += 1
        for g, z in enumerate(rows):
            if (b, g) not in keep:
                controls = args[j].split()
                controls[2] = "0"
                args[j] = " ".join(controls)
            else:
                selected.append(" ".join(map(str, [*leaves, *z, *keep[b, g][2:6]])))
            j += 1
        j += 1
    source = Path(Q.P.E.__file__).with_suffix(".cpp")
    prog = (
        source.read_text()
        .split("if(!row.example[0])")[0]
        .replace("int main(){", PRE + "int main(){")
        .replace("int t,k,n,p;", "install();int t,k,n,p;")
    )
    prog += Q.P.MORE.split("int smallest=")[0] + START + WORK
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "metarun"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-xc++",
                "-I",
                str(source.parent),
                "-march=native",
                "-O2",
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
    rows = []
    for line in records.splitlines():
        q = list(map(int, line.split()))
        i = keep[q[0], q[1]]
        proof = {"old": i, "tests": q[:14]}
        if len(q) > 14:
            proof["pair"] = q[14:21]
            proof["goal"] = q[21] + (q[22] << 64)
            stock = []
            j = 23
            for u in range(1, 16):
                m, n = q[j : j + 2]
                j += 2
                if m:
                    stock.append(
                        [
                            u,
                            m,
                            b"".join(
                                v.to_bytes(4, "little") for v in q[j : j + n]
                            ).hex(),
                        ]
                    )
                j += n
            assert j == len(q) and sum(r[1] for r in stock) == 16
            proof["stock"] = stock
        rows.append(proof)
    assert len(rows) == len(keep) == 42
    print(len(rows), sum("pair" in r for r in rows), flush=True)
    return {"studies": rows, "counts": old["counts"]}


if __name__ == "__main__":
    emit(run)
