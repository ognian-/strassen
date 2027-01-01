"""Exposed-width two interrogation with adaptive equality tests."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.stopaddress import games
from ..fiftysix._datescope import instance
from ..sixtytwo.choicesactual import VARIANT
from ._write import emit

SEARCH = (
    VARIANT.split("bool one(")[0]
    + r"""
uint64_t memo2[1<<23];
long long avoid=0;
long long at[14];
unsigned obs[320];
const unsigned Q=(1u<<28)-1;
inline bool one(B x,B u){
    if(!u.any()||stop(x))return true;
    unsigned allowed0=0,allowed1=0;
    for(unsigned b=permission[u.first()];b;b&=b-1){
        int j=countr_zero(b);
        B bad=x-allowed[j];
        if((u&bad).any())continue;
        unsigned p=Q,q=Q;
        for(int i=0;i<5;i++)
            for(uint64_t a=bad.a[i];a;a&=a-1){
                unsigned h=obs[64*i+countr_zero(a)];
                p &= h;
                q &= ~h;
                if(!(p|q))break;
            }
        allowed0|=p;
        allowed1|=q;
    }
    if(!(allowed0|allowed1))return false;
    unsigned p=Q,q=Q;
    for(int i=0;i<5;i++)
        for(uint64_t a=u.a[i];a;a&=a-1){
            unsigned h=obs[64*i+countr_zero(a)];p&=h;q&=~h;
            if(!(p|q))break;
        }
    return ((allowed0|p)&(allowed1|q))!=0;
}
bool solve(B x,B u,int t,uint64_t transcript){
    if(++visits>2400000)throw visits;
    ++at[t];
    if(!u.any()||stop(x))return true;
    if(!t)return false;
    int count=0;
    for(int j=0;j<answers;j++)if((u&forced[j]).any())++count;
    if(count>(1<<(t-1)))return false;
    if(t==1)return one(x,u);
    long long ix=((transcript*0x9e3779b97f4a7c15ull)>>41);
    if(memo2[ix]==transcript){hits++;return false;}
    if(t==2){
        bool pass=false;
        for(B q:yes)
            if(one((x-q)|u,u-q)&&one((x&q)|u,u&q)){pass=true;break;}
        if(!pass)memo2[ix]=transcript;return pass;
    }

    struct Trial {int rank,h; bool flip;};
    Trial cand[28];int m=0;
    for(int h=0;h<28;h++){
        B q=yes[h],lo=x-q,hi=x&q;
        if(!hi.any()||!lo.any())continue;
        int a=(u-q).size()*t+lo.size();
        int b=(u&q).size()*t+hi.size();
        cand[m++]={max(a,b),h,b>a};
    }
    sort(cand,cand+m,[](Trial a,Trial b){return a.rank<b.rank;});
    for(int i=0;i<m;i++){
        auto [r,h,f]=cand[i];
        B q=f?(all-yes[h]):yes[h];
        if(count>(1<<max(0,t-2))&&t>=2&&t<=4){
            int a=0,b=0;
            for(int j=0;j<answers;j++){
                a+=((u-q)&forced[j]).any();
                b+=((u&q)&forced[j]).any();
            }
            if(max(a,b)>(1<<(t-2)))continue;
        }
        auto with=[&](int side){
            uint64_t val=2*h+side+1, mask=0;
            for(uint64_t z=transcript; z&&(z&63)<val;z>>=6)mask=(mask<<6)|63;
            return (transcript&mask)|((transcript&~mask)<<6)|(val*(mask+1));
        };

        if(solve((x-q)|u,u-q,t-1,with(f))){

            if(solve((x&q)|u,u&q,t-1,with(!f))){
                return true;
            }
        }

    }
    memo2[ix]=transcript;return false;
}
int main(){
"""
    + VARIANT.split("int main(){")[1]
    .split("    for(int j:{")[0]
    .replace("all.set(i);", "all.set(i);obs[i]=x;")
    + r"""
    for(int d:{5,4,3,2,1}){
        B x=all,u=all;uint64_t w=0;
        int k=0;
        for(int h=0;h<d;h++){
            auto [j,b,c]=tree[k];k=b;
            x=(x-yes[j])|u; u=u-yes[j];
            uint64_t val=2*j+1, mask=0;
            for(uint64_t z=w; z&&(z&63)<val;z>>=6)mask=(mask<<6)|63;
            w=(w&mask)|((w&~mask)<<6)|(val*(mask+1));
        }
        int good=-1;
        try{good=solve(x,u,t-d,w);}
        catch(long long){}
        cout<<d<<" "<<x.size()<<" "<<u.size()<<" "<<good<<" "<<visits<<" "<<hits;
        for(int h=0;h<10;h++)cout<<" "<<at[h];cout<<endl;
        if(good<0)return 0;
    }
}
"""
)


def run():
    _, A, V, T = list(games())[1]
    rows, n = instance(V, A)
    stream = [(len(rows), n, len(T), 10, 0), *rows, *T]
    with TemporaryDirectory() as d:
        path = Path(d) / "spent"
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
            input=SEARCH,
            text=True,
        )
        s = check_output(
            [str(path)],
            input="".join(" ".join(map(str, row)) + "\n" for row in stream),
            text=True,
        )
    data = [list(map(int, l.split())) for l in s.splitlines()]
    print(data, flush=True)
    return data


if __name__ == "__main__":
    emit(run)
