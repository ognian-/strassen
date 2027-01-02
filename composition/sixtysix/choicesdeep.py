"""Two independent placement swaps on actual six-cell support."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import past
from ._write import emit

CPP = r"""
#include <unordered_map>
#include <cassert>
#include <iostream>
using namespace std;
using u=unsigned long long;
struct S{u a,b,c;bool operator==(S v)const{return a==v.a&&b==v.b&&c==v.c;}};
struct H{size_t operator()(S s)const{return (s.a*0x918cc335faad12abULL+s.b*0x6bbdc63fa9541b1ULL+s.c*0xae145071381ad5efULL);}};
u pos,Q[8];
unordered_map<S,int,H>D;
int depth(u p,S s){
    if(p&s.c)return 2;
    if(p&s.b)return 1;
    return 0;
}
bool tree(S v,int t){
    if(!(v.a&pos)||!(v.a&~pos))return true;
    if(t<=depth(pos,v)+depth(~pos,v))return false;
    auto it=D.find(v);if(it!=D.end()&&it->second>=t)return false;
    if(D.size()>750000)throw 1;
    for(int i:{6,7,0,1,2,3,4,5}){
      u x=Q[i];
      if(!(v.a&x)||!(v.a&~x))continue;
      if(__builtin_popcountll(v.a&x)<__builtin_popcountll(v.a&~x))x=~x;
      auto ok=[&](u m){return tree({(v.a&m)|v.b,(v.b&m)|v.c,v.c&m},t-1);};
      if(ok(x)&&ok(~x))return true;
    }
    D[v]=t;return false;
}
int main(){
    cin>>pos;
    for(auto &x:Q)cin>>x;
    u P;cin>>P;
    for(int i:{2,1}){
       D.clear();
       S s{~0ULL,i==1?~0ULL:P,P};
       for(int t=14-2*i;t<=16-2*i;t++){
          int z=-1;
          try{z=tree(s,t);}catch(int){}
          cout<<i<<" "<<t<<" "<<D.size()<<" "<<z<<endl;
          if(z!=0)break;
       }
    }
}
"""


def run():
    data = []
    for w, x, m in past(54, "hubreads")["masks"]:
        p = w & 15
        if w >> 8 & 3 and w >> 10 == 0 and p in (9, 3, 6, 12):
            assert (p & 1) != (p >> 2 & 1) and (p >> 1 & 1) != (p >> 3)
            v = w >> 4
            data.append(
                (v + 64 * (p & 1) + 128 * (p >> 3), x, int(bool(v & 3 and v & 12)))
            )
    assert len(set(data)) == len(data) == 64
    array = [
        sum(x << i for i, (w, x, y) in enumerate(data)),
        *[sum((w >> j & 1) << i for i, (w, x, y) in enumerate(data)) for j in range(8)],
        sum(y << i for i, (w, x, y) in enumerate(data)),
    ]
    with TemporaryDirectory() as d:
        path = Path(d) / "raw"
        check_output(
            ["g++", "-x", "c++", "-std=c++20", "-O3", "-", "-o", str(path)],
            input=CPP,
            text=True,
        )
        s = check_output([str(path)], input=" ".join(map(str, array)), text=True)
    print(s, flush=True)
    return {
        "words": data,
        "decisions": [list(map(int, l.split())) for l in s.splitlines()],
    }


if __name__ == "__main__":
    emit(run)
