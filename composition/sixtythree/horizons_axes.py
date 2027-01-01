"""Small signed programs and the codimension-three exterior selection bound."""

import subprocess
import tempfile
from itertools import product
from math import isqrt
from pathlib import Path

from ..sixtyone.horizons_stocks import old
from ._write import emit

SEARCH = r"""
#include <stdio.h>
int a[20]={1},m,active,miss[2100],count;
int used[20][2100]={};
void hit(int i,int p){
    printf("%d %d",m,p);
    for(int z=0;z<=i;z++)printf(" %d",a[z]);
    puts("");
    miss[p]=0;
    active--;
}
void trial(int i,int left,int y){
    int x=a[i];count++;
    if(miss[x])hit(i,x);
    if(!left||!active)return;
    int lb=(m>>(left-1))+1;
    for(int k=i;k>=0;k--){
        int z=x+a[k];
        if(z>y&&z>=lb){a[i+1]=z;trial(i+1,left-1,z);}
    }
    if(lb>=y)return;
    for(int k=i;k>=0;k--){
        int z=x-a[k];if(z<0)z=-z;
        if(!z)continue;
        if(left>1&&z+y<=(m>>(left-2)))continue;
        int t=0;while(t<=i&&a[t]!=z)t++;
        if(t>i){a[i+1]=z;trial(i+1,left-1,y);}
    }
}
// No star, monotonicity, first-operand or next-step restriction.
void all(int i,int left,int y){
    int x=a[i];count++;
    if(x>=461)for(int j=461;j<=499;j++)if(miss[j]&&x%j==0)hit(i,j);
    if(!left)return;
    int t=count;
    for(int k=0;k<=i;k++)used[i][a[k]]=t;
    int lb=(461+(1<<(left-1))-1)>>(left-1);
    for(int j=i;j>=0;j--)for(int k=j;k>=0;k--){
        int z=a[j]+a[k];
        if(used[i][z]!=t&&(z>=lb||y>=lb)){
           used[i][z]=t;a[i+1]=z;all(i+1,left-1,z>y?z:y);
        }
        if(y<lb)continue;
        z=a[j]-a[k];if(z<0)z=-z;
        if(z&&used[i][z]!=t){used[i][z]=t;a[i+1]=z;all(i+1,left-1,y);}
    }
}
int main(){
    for(int b=4;b<=11;b++){
        m=1<<(b-3);active=count=0;
        for(int p=m+1;p<2*m;p+=2){
            int t=3;while(t*t<=p&&p%t)t+=2;
            if(t*t>p){miss[p]=1;active++;}
        }
        trial(0,b,1);
    }
    count=0;
    all(0,11,1);
    printf("0 %d\n",count);
}
"""


def small():
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "add"
        subprocess.run(
            ["cc", "-xc", "-O2", "-", "-o", str(path)],
            check=True,
            input=SEARCH,
            text=True,
        )
        words = subprocess.check_output([str(path)], text=True)
    data = [list(map(int, r.split())) for r in words.splitlines()]
    steps = data.pop()[1]
    solved = {}
    for m, p, *chain in data:
        assert len(chain) <= m.bit_length() + 3
        assert chain[0] == 1 and not chain[-1] % p and all(v % p for v in chain[:-1])
        for h, x in enumerate(chain[1:], 1):
            assert any(
                abs(a + c * b) == x
                for a, b, c in product(chain[:h], chain[:h], (-1, 1))
            )
        solved[p] = chain
    holes = [
        p
        for p in range(3, 512, 2)
        if p not in solved and all(p % d for d in range(2, isqrt(p) + 1))
    ]
    assert holes == [461, 463, 467, 491, 499]
    return {"programs": solved, "miss": holes, "exhaustive": steps}


def high():
    # r exterior switches touched by the whole plane. Each can
    # remain untouched by at most one of the three active directions.
    programs = {}
    totals = {}
    for r in range(1, 5):
        sets = set()
        for x, y, z in product(range(r), repeat=3):
            if x + y + z > r:
                continue
            for a, b, c in product((-1, 1), (-1, 1), (-1, 0, 1)):
                k = (1 << r) + (a << x) + (b << y) + (c << z)
                if 4 * k >= 7 * (1 << r):
                    sets.add(k)
        totals[r] = sorted(sets)

        def search(q, r=r, sets=sets):
            for u, v in product(q, repeat=2):
                if u in sets and v % 2 and v <= 1 + (1 << r):
                    programs.setdefault((r, u, v), q)
            if len(q) == r + 3 or not sets:
                return
            for x in sorted(
                {abs(k + s * h) for k, h, s in product(q, q, (-1, 1))} - set(q) - {0}
            ):
                search([*q, x])

        search([1])
        assert all(
            (r, u, v) in programs for u in sets for v in range(1, 2 + (1 << r), 2)
        )
    bounds = []
    for m in range(8, 29):

        def price(d, e, m=m):
            left = 3 * m
            seq = []
            for limit in [m - d, *([m - e] * 5), 0]:
                seq.append(min(left, limit))
                left -= seq[-1]
            return sum(1 << j for j in seq)

        a, b = price(1, 4), price(2, 3)
        assert max(a, b) <= (204 if m == 8 else (3 << (m - 2)))
        bounds.append([m, a, b])
    return {
        "tops": totals,
        "recipes": [[*k, z] for k, z in sorted(programs.items())],
        "bounds": bounds,
    }


def run():
    return {
        "small": small(),
        "plane": high(),
        "older": old(61, "horizons_sections")["paths"],
    }


if __name__ == "__main__":
    emit(run)
