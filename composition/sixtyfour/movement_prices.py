"""Group the actual ordinary names by price before reconstructing representatives."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtythree import movement_third as old
from ._write import emit

CPP = r"""
#include<cstdio>
#include<cassert>
#include<bitset>
#include<vector>
using namespace std;
using K=unsigned long long;
using Z=bitset<512>;
struct Row{K m=0;int d=0;int w=0;Z live;};
vector<Row> R;
int n,g,p,r,group[512],cap[60],hits[60],top[14],price[60],seq[14];
Z M[60];
K lo(K x){return x&-x;}
int low(K x){return __builtin_ctzll(x);}
int calls=0,passed=0,physical=0,stopped=0,found=0;
void assign(Z V,Z A,int k){
    if(stopped || found)return;
    if(++physical>200000){stopped=1;return;}
    Z branch;
    int best=900;
    for(const Row& u:R){
        int need=u.d-int((A&u.live).count());
        if(need<=0)continue;
        Z a=V&u.live;
        int available=a.count();
        if(available<need)return;
        if(best>available)best=available,branch=a;
    }
    if(!k){
        found=1;
        printf("solution");
        for(int i=0;i<14;++i)printf(" %d",seq[i]);
        puts("");
        return;
    }
    assert(branch.any());
    while(branch.any()&&!stopped&&!found){
        int j=branch._Find_first(),a=group[j];
        branch.reset(j);
        V.reset(j);
        --hits[a];seq[14-k]=j;
        Z P=A;P.set(j);
        assign(hits[a]?V:V&~M[a],P,k-1);
        ++hits[a];
    }
}
void search(K V,int k){
    if(stopped || found)return;
    if(++calls>500000){stopped=1;return;}
    int slack=12*k;
    for(int i=0;i<g;++i)price[i]=0;
    for(int i=0;i<p;++i)if(R[i].d>0){
        slack-=R[i].d*R[i].w;
        for(K w=R[i].m;w;w^=lo(w))price[low(w)]+=R[i].w;
    }
    if(slack<0)return;
    for(K w=V;w;w^=lo(w)){
        int j=low(w);
        if(hits[j]==cap[j]||price[j]<12-slack)V^=lo(w);
    }
    K opts=0;
    int min=70;
    for(int i=0;i<r;++i)if(R[i].d>0){
        if(R[i].d>k)return;
        K avail=R[i].m&V;
        int count=__builtin_popcountll(avail);
        if(!count)return;
        if(count<min)min=count,opts=avail;
    }
    if(!k){
        ++passed;
        Z all;
        // The current R.d values have already charged each selected
        // signature in full, even if a physical address misses this row.
        for(int i=0;i<g;++i)if(hits[i])all|=M[i];
        for(auto& u:R){
            for(K w=u.m;w;w^=lo(w))u.d+=hits[low(w)];
        }
        assign(all,Z(),14);
        for(auto& u:R){
            for(K w=u.m;w;w^=lo(w))u.d-=hits[low(w)];
        }
        return;
    }
    assert(opts);
    while(opts&&!stopped&&!found){
        K bit=lo(opts);opts^=bit;int a=low(bit);
        ++hits[a];
        for(auto& u:R)u.d-=!!(bit&u.m);
        search(V,k-1);
        for(auto& u:R)u.d+=!!(bit&u.m);
        --hits[a];
        V^=bit;
    }
}
int main(){
    assert(scanf("%d%d%d%d",&n,&g,&r,&p)==4);
    for(int j=0;j<n;++j){
        assert(scanf("%d",group+j)==1);
        int a=group[j];M[a].set(j);++cap[a];
    }
    for(int i=0;i<r;++i){
        Row u;int z;
        assert(scanf("%d%d%d",&u.d,&u.w,&z)==3);
        while(z--){int j;assert(scanf("%d",&j)==1);u.m|=1ull<<group[j];u.live.set(j);}
        R.push_back(u);
    }
    search((1ull<<g)-1,14);
    printf("%d %d %d %d %d\n",calls,passed,physical,stopped,found);
}
"""


def run():
    _, _, arcs, _ = old.reconstruct()
    rows = old.weak(arcs)
    used = [(*rows[i], w) for i, w in old.PRICES.items()]
    grouped = {}
    names = []
    address = []
    for j in range(1669):
        key = tuple(i for i, (x, d, w) in enumerate(used) if x >> j & 1)
        if sum(used[i][2] for i in key) < 8:
            continue
        names.append(j)
        address.append(grouped.setdefault(key, len(grouped)))
    assert (len(names), len(grouped)) == (457, 53)
    base = sum(1 << j for j in names)
    slim = []
    for x, d in sorted(
        {(x & base, d) for x, d in rows}, key=lambda p: (p[0].bit_count(), -p[1], p[0])
    ):
        if not any(t >= d and y & x == y for y, t, _ in slim[:128]):
            slim.append((x, d, 0))
    data = [len(names), len(grouped), len(used) + len(slim), len(used), *address]
    for x, d, w in used + slim:
        e = [i for i, j in enumerate(names) if x >> j & 1]
        data.extend([d, w, len(e), *e])
    with TemporaryDirectory() as t:
        exe = Path(t) / "test"
        check_output(
            ["g++", "-x", "c++", "-std=c++17", "-march=native", "-O2", "-", "-o", exe],
            input=CPP,
            text=True,
        )
        text = check_output([exe], text=True, input=" ".join(map(str, data)))
    print(text, flush=True)
    stats = list(map(int, text.splitlines()[-1].split()))
    solution = []
    if stats[-1]:
        solution = [names[int(j)] for j in text.splitlines()[0].split()[1:]]
        mask = sum(1 << j for j in solution)
        assert mask.bit_count() == 14 and all(
            (mask & x).bit_count() >= d for x, d in rows
        )
    return {
        "stats": stats,
        "solution": solution,
        "groups": len(grouped),
        "rows": len(slim),
    }


if __name__ == "__main__":
    emit(run)
