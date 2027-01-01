"""Fifth scattered rewrite with answer-history memoization."""

from itertools import islice
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.stopaddress import games
from ..fiftysix._datescope import instance
from ..sixtyone.choicesfour import report
from ._write import emit

SOURCE = r"""
#include "composition/fiftyfour/questions.hpp"
using B=Bits<5>;
vector<array<int,3>> tree;
B all,yes[28],allowed[32],forced[32];
int answers,permission[320];
int fresh=0,stamp=0;
struct Key {
    B x,u; int k;
    bool operator==(const Key&) const = default;
};
struct Hash{
    size_t operator()(const Key& s) const {
        uint64_t z=s.k;
        for(auto t:s.u.a)z=(z^t)*0x9e3779b97f4a7c15ull;
        for(auto t:s.x.a)z=(z^t)*0x9e3779b97f4a7c15ull;
        return z^(z>>31);
    }
};
unordered_map<Key,int,Hash> memo;
long long visits=0,hits=0,cuts=0;
bool stop(B x){
    if(!x.any())return true;
    for(unsigned b=permission[x.first()];b;b&=b-1)
        if(!(x-allowed[countr_zero(b)]).any())return true;
    return false;
}
bool one(B x,B u){
    if(!u.any()||stop(x))return true;
    if(!stop(u))return false;
    for(B q:yes){
        if((!(u-q).any()||stop((x-q)|u))&&(!(u&q).any()||stop((x&q)|u)))return true;
    }
    return false;
}
bool go(B x,B u,int k,int t,int d){
    if(++visits>125000000)throw visits;
    if(!u.any()||stop(x))return true;
    auto [a,l,r]=tree[k];
    if(a<0&&t>2){
        if(!fresh)return true;
        if(fresh==2)return false;
        a=-1;l=r=k;d=t;
    }
    if(t<=4){
        int count=0;
        bool early=!fresh&&t==4&&(tree[l][0]<0||tree[r][0]<0);
        if(!early)for(int j=0;j<answers;j++)if((u&forced[j]).any()&&++count>(1<<(t-1))){
            cuts++;return false;
        }
    }
    if(t==2){
        for(B q:yes)
            if(one((x-q)|u,u-q)&&one((x&q)|u,u&q))return true;
        return false;
    }
    if(d){
        auto it=memo.find({x,u,k*16+t});
        if(it!=memo.end()&&it->second>=d){hits++;return false;}
    }
    for(int h=-1;h<(d?28:0);h++){
        if(h==a)continue;
        int b=d-(h!=-1);
        B q=yes[h<0?a:h];
        if(go((x-q)|u,u-q,l,t-1,b)&&go((x&q)|u,u&q,r,t-1,b))return true;
    }
    if(d&&memo.size()<1100000)memo[{x,u,k*16+t}]=d;
    return false;
}
int main(){
    int n,m,t;cin>>n>>answers>>m>>t>>fresh;
    for(int i=0;i<n;i++){
        unsigned x;cin>>permission[i]>>x;
        all.set(i);
        for(int k=0;k<28;k++)if(x>>k&1)yes[k].set(i);
        for(int k=0;k<answers;k++){
            if(permission[i]>>k&1)allowed[k].set(i);
            if(permission[i]==(1<<k))forced[k].set(i);
        }
    }
    tree.resize(m);
    for(auto &v:tree)for(int &x:v)cin>>x;
    auto [a,l,r]=tree[0];
    for(int j=0;j<28;j++){
        int d=5-(j!=a);
        for(int side=0;side<=1;side++){
            int good=-1;
            try{good=go(all,side?(all&yes[j]):(all-yes[j]),side?r:l,t-1,d);}
            catch(long long){}
            cout<<j<<" "<<side<<" "<<good<<" "<<visits<<" "<<hits<<" "<<cuts<<" "<<memo.size()<<endl;
            if(good<0)return 0;
        }
    }
}
"""


def run():
    output = []
    with TemporaryDirectory() as d:
        path = Path(d) / "fifth"
        check_output(
            [
                "g++",
                "-x",
                "c++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-I.",
                "-",
                "-o",
                str(path),
            ],
            input=SOURCE,
            text=True,
        )
        for sh, A, V, T in islice(games(), 2):
            rows, n = instance(V, A)
            output.append([])
            for mode in [0, 1] if sh[0] == 4 else [0]:
                stream = [(len(rows), n, len(T), 9 + (sh[0] == 3), mode), *rows, *T]
                result = check_output(
                    [str(path)],
                    input="".join(" ".join(map(str, row)) + "\n" for row in stream),
                    text=True,
                )
                data = [list(map(int, l.split())) for l in result.splitlines()]
                print(
                    sh,
                    mode,
                    data[-1],
                    [k for k, b, g, *_ in data if g and not b],
                    flush=True,
                )
                output[-1].append(data)
    return report(output)["panels"]


if __name__ == "__main__":
    emit(run)
