"""A ladder of compulsory settings. An actual mixed polynomial, signed tails."""

from functools import reduce
from itertools import combinations
from operator import and_

from ..sixty.observations_divided import scale, subsets
from ..sixtyone.observations_digits import past, purchase
from ._write import emit


def ladder(n):
    N = n * n
    Z = [5**j for j in range(1, n + 1)]
    T = [x + 5**N for x in Z]
    D = [N - j for j in range(1, n + 1)]
    counts = [0] * n
    sets = []
    for A in subsets(Z):
        p = max(
            [0] + [d - scale(z, A) for z, d in zip(Z, D, strict=True) if z not in A]
        )
        good = [j for j, x in enumerate(T) if p + scale(x, A) == D[j]]
        assert len(good) <= 1
        for j in good:
            assert set(Z[:j]) <= set(A) and Z[j] not in A
            counts[j] += 1
            if len(A) == j:
                sets.append([j, p])
    assert len(sets) == n
    return [n, N, counts, sorted(sets)]


def bits(w, q):
    Y = [0]
    for i, c in enumerate([q, *w]):
        Y += [v + (c << i) for v in Y]
    return [sum((y >> b & 1) << i for i, y in enumerate(Y)) for b in range(11)]


def read(w, pair, k=4):
    T = [v for q in pair for v in bits(w, q)]
    B = {}

    def red(v, add=False):
        while v:
            h = v.bit_length()
            if h not in B:
                if add:
                    B[h] = v
                return 1
            v ^= B[h]
        return 0

    full = (1 << 1024) - 1
    R = []
    for d in range(k + 1):
        for S in combinations(T, d):
            red(reduce(and_, S, full), True)
        R.append(
            [
                len(B),
                sum(
                    red(sum((v >> j & 1) << v for v in range(1024))) << j
                    for j in range(10)
                ),
            ]
        )
    return R


# Compare selector, difference coordinates. Process the shifted half in
# the first eight words so mixed terms reduce only there.
SOURCE = r"""
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef struct { uint64_t a[16]; } V;
static V B[1024],Y[20][11],W[21],H[10],P[1024];
static int rank;
static int reduce(V t, int q, int add){
 for(int i=q;i>=0;--i)while(t.a[i]){
   int h=i*64+63-__builtin_clzll(t.a[i]);
   if(!B[h].a[i]){
     if(add){B[h]=t;++rank;} return 1;
   }
   for(int j=0;j<=i;++j)t.a[j]^=B[h].a[j];
 }
 return 0;
}
static void add(V t,int u,int v,int d,int n){
 for(int k=u;k<v;++k){
   V a={0}; int s=(k>=11?8:16);
   uint64_t m=0;
   for(int j=0;j<s;++j)m|=a.a[j]=t.a[j]&W[k].a[j];
   if(!m)continue;
   if(k>=n)reduce(a,s-1,1);
   if(d>1)add(a,k+1,v,d-1,n);
 }
}
int main(void){
 int n,L[20],R[10]={0};
 if(scanf("%d",&n)!=1)return 1;
 for(int u=0;u<20;++u)if(scanf("%d",&L[u])!=1)return 2;
 V F;memset(&F,255,sizeof F);
 for(int t=0;t<n;++t){
   for(int u=1;u<=9;++u)if(scanf("%d",&R[u])!=1)return 3;
   memset(Y,0,sizeof Y);
   for(int m=0;m<1024;++m){
     int x=(m>>1)+(m&1?0:512);
     uint64_t bit=(uint64_t)1<<(x%64);
     unsigned y=0;
     for(int i=0;i<10;++i)if((m>>i)&1){
       H[i].a[x/64]|=bit; y+=((unsigned)R[i])<<i;
     }
     for(int u=0;u<20;++u){
       unsigned z=y+(m&1?L[u]:0);
       for(int j=0;j<11;++j)if((z>>j)&1)Y[u][j].a[x/64]|=bit;
     }
   }
   for(int a=0;a<20;++a){
     memset(B,0,sizeof B); rank=0;
     memcpy(W,Y[a],sizeof Y[a]); reduce(F,15,1);add(F,0,11,4,0);
     memcpy(P,B,sizeof P);int old=rank;
     for(int b=a+1;b<20;++b){
       memcpy(B,P,sizeof P);rank=old;
       for(int k=1;k<11;++k)for(int j=0;j<8;++j)
         W[k+10].a[j]=Y[a][k].a[j]^Y[b][k].a[j];
       add(F,0,21,4,11);
       int missing=0;for(int k=0;k<10;++k)missing|=reduce(H[k],15,0)<<k;
       printf("%d %d ",rank,missing);
     }
   }
   printf("\n");
 }
 return 0;
}
"""


def panel(tails, Q):
    import subprocess
    from pathlib import Path
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as d:
        path = Path(d) / "mixed"
        subprocess.run(
            ["cc", "-xc", "-std=c11", "-O3", "-", "-o", path],
            input=SOURCE,
            text=True,
            check=True,
        )
        request = [len(tails), *Q]
        for w, *_ in tails:
            request.extend(w)
        raw = subprocess.check_output(
            [path], text=True, input=" ".join(map(str, request))
        ).splitlines()
    out = []
    for ln in raw:
        v = list(map(int, ln.split()))
        assert len(v) == 380
        out.append(list(zip(v[::2], v[1::2], strict=True)))
    return out


def run():
    old = past(62, "observations_digits")
    assert len(old["tail"]) == 8 and all(all(x[0]) for x in old["tail"])
    tails = past(61, "observations_digits")["tails"]
    pair = old["lows"][:2]
    control = purchase([226, 116], [2, 1], (101, 141))
    full = panel(tails, old["lows"])
    checks = [read(w, pair) for w, *_ in tails]
    assert all(list(a[0]) == b[-1] for a, b in zip(full, checks, strict=True))
    solutions = [
        [
            q
            for q, (_, mask) in zip(combinations(old["lows"], 2), t, strict=True)
            if not mask
        ]
        for t in full
    ]
    return {
        "all": full,
        "usable": solutions,
        "shared": sorted(set.intersection(*map(set, solutions))),
        "control": control,
        "ladder": [ladder(n) for n in range(2, 9)],
        "pair": pair,
        "tests": checks,
    }


if __name__ == "__main__":
    emit(run)
