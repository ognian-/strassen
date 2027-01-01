"""Spent-depth check for surviving fifth-change roots."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.stopaddress import games
from ..fiftysix._datescope import books, instance, replay
from ._write import emit
from .choicesfifth import SOURCE

VARIANT = (
    SOURCE.split("bool go(")[0]
    + r"""
vector<array<int,3>> out;
bool finish(B x){
    if(!x.any()){out.push_back({-1,0,0});return true;}
    for(unsigned b=permission[x.first()];b;b&=b-1)
        if(!(x-allowed[countr_zero(b)]).any()){
            out.push_back({-1,countr_zero(b),0});
            return true;
        }
    return false;
}
bool spent(B x,int t){
    if(finish(x))return true;
    if(t==0)return false;
    int count=0;
    for(int j=0;j<answers;j++)if((x&forced[j]).any()&&++count>(1<<t))return false;
    int v=out.size();
    for(int j=0;j<28;j++){
        B q=yes[j];
        if(!(x-q).any()||!(x&q).any())continue;
        out.push_back({});
        if(spent(x-q,t-1)){
            int r=out.size();
            if(spent(x&q,t-1)){out[v]={j,v+1,r};return true;}
        }
        out.resize(v);
    }
    return false;
}
bool go(B x,B u,int k,int t,int d){
    if(++visits>12500000)throw visits;
    if(!u.any())return spent(x,t+3);
    if(finish(x))return true;
    if(!t)return false;
    auto [a,l,r]=tree[k];
    if(a<0||t<=2){a=-1;l=r=k;d=t;}
    if(t<=4){
        int count=0;
        for(int j=0;j<answers;j++)if((u&forced[j]).any()&&++count>(1<<(t-1))){
            cuts++;return false;
        }
    }
    if(t==1&&!stop(u))return false;
    if(t==2){
        bool pass=false;
        for(B q:yes)
            if(one((x-q)|u,u-q)&&one((x&q)|u,u&q)){pass=true;break;}
        if(!pass)return false;
    }
    if(d){
        auto it=memo.find({x,u,k*16+t});
        if(it!=memo.end()&&it->second>=d){hits++;return false;}
    }
    int v=out.size();
    for(int h=-1;h<(d?28:0);h++){
        if(h==a)continue;
        int b=d-(h!=-1),j=h<0?a:h;
        B q=yes[j];
        out.push_back({});
        if(go((x-q)|u,u-q,l,t-1,b)){
            int idx=out.size();
            if(go((x&q)|u,u&q,r,t-1,b)){out[v]={j,v+1,idx};return true;}
        }
        out.resize(v);
    }
    if(d&&memo.size()<1100000)memo[{x,u,k*16+t}]=d;
    return false;
}
int main(){
"""
    + SOURCE.split("int main(){")[1].split("    for(int j=0;j<28;j++){")[0]
    + r"""
    for(int j:{15,22,23,25,26,27}){
        int d=5-(j!=a);
        out.assign(1,{});
        for(int side=0;side<=1;side++){
            int good=-1;
            int idx=out.size();
            try{good=go(all,side?(all&yes[j]):(all-yes[j]),side?r:l,t-1,d);}
            catch(long long){}
            cout<<j<<" "<<side<<" "<<good<<" "<<visits<<" "<<hits<<" "<<cuts<<" "<<memo.size()<<endl;
            if(good<0)return 0;
            if(!good)break;
            if(side){
                out[0]={j,1,idx};
                for(auto [b,c,e]:out)cout<<b<<" "<<c<<" "<<e<<endl;
                return 0;
            }
        }
    }
}
"""
)


def run():
    _, A, V, T = next(games())
    rows, n = instance(V, A)
    stream = [(len(rows), n, len(T), 9, 0), *rows, *T]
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
            input=VARIANT,
            text=True,
        )
        s = check_output(
            [str(path)],
            input="".join(" ".join(map(str, row)) + "\n" for row in stream),
            text=True,
        )
    data = [list(map(int, l.split())) for l in s.splitlines()]
    history = [r for r in data if len(r) == 7]
    tree = [r for r in data if len(r) == 3]
    checks = []
    print(n, history, len(tree), flush=True)
    if tree:
        checks = replay(V, A, tree, books([7] * n, [4] * n, 2), 2)
        assert checks[0] == 16
    return {"visits": history, "tree": tree, "checks": checks}


if __name__ == "__main__":
    emit(run)
