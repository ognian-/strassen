"""One physical packet permutation and a quotient of all promised reply tables."""

from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from subprocess import run as invoke
from tempfile import TemporaryDirectory

from ..sixtytwo.observations_tables import audit, past, signvec, transfers, verify
from ._write import emit

PROGRAM = r"""
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static unsigned char v[1<<20];
static void wht(int*u,int n){
 for(int s=1;s<n;s*=2)for(int j=0;j<n;j+=s*2)for(int i=0;i<s;i++){
 int a=u[j+i],b=u[j+i+s];u[j+i]=a+b;u[j+i+s]=a-b;
 }
}
int main(){
 int factors[16][16];
 for(int i=0;i<16;++i){
  int h[16]={};
  for(int j=0;j<4;++j){h[j]=j?1:-1;h[j+12]=(i>>j&1)?-1:1;}
  wht(h,16);for(int j=0;j<16;++j)factors[i][j]=abs(h[j]);
 }
 int hist[65]={};
 for(int s=0;s<(1<<16);++s){
  int h[16];for(int j=0;j<16;++j)h[j]=(s>>j&1)?-1:1;
  wht(h,16);
  for(int i=0;i<16;++i){
   int r=0;
   for(int j=0;j<16;++j)r+=4-2*(abs(h[j])==factors[i][j])-2*(!h[j]&&!factors[i][j]);
   v[16*s+i]=r;++hist[r];
  }
 }
 int best=99,code=0,alt=0;
 for(int k=0;k<65;++k)if(hist[k])printf("%d %d\n",k,hist[k]);
 for(int i=0;i<20;++i)for(int j=i+1;j<20;++j){
  int q=((1<<20)-1)^(1<<i)^(1<<j);
  for(int k=0;k<(1<<20);++k)if(v[k]+8<best&&v[k^q]+10<best){
   best=v[k]+8>v[k^q]+10?v[k]+8:v[k^q]+10;code=k;alt=k^q;
  }
 }
 printf("%d %d %d %d %d\n",best,code,alt,v[code],v[alt]);
}
"""


def first():
    # Ordinary packets on the low half and two high blocks.
    S = [*range(8), 9, 10]
    K = [
        sum(((x & t).bit_count() % 2) << j for j, x in enumerate(S)) for t in range(16)
    ]
    h = [sum((u ^ v).bit_count() != 5 for v in K) for u in range(1024)]
    assert min(h) == 8
    flips = [i for i in range(1024) if i.bit_count() == 3]
    assert min(max(h[i], h[i ^ j]) for i in range(1024) for j in flips) == 10
    assert (h[6], h[6 ^ 262]) == (8, 10)
    with TemporaryDirectory() as d:
        path = Path(d) / "layout"
        invoke(
            ["cc", "-xc", "-std=c11", "-O2", "-", "-o", path],
            text=True,
            input=PROGRAM,
            check=True,
        )
        rows = [
            list(map(int, t.split()))
            for t in check_output([path], text=True).splitlines()
        ]
    opt, F, G, x, y = rows[-1]
    assert opt == 42 and x == y == 32
    # All sixteen exceptional bits at the first sixteen singleton endpoints are in the same board.
    H = transfers()["labels"]
    A = signvec(H[1], 21, 64)
    B = signvec(H[3], 39, 64)
    A = A + [-s for s in A]
    B = B + [-s for s in B]
    base = past(61, "observations_halves")["demos"][0][1]["g"]
    g = [-1] * 128
    slots = [(base.index(i), base.index(i + 64)) for i in range(64)]
    free = list(range(11))
    free.remove(9)
    for k, j in enumerate(S):
        p = next(p for p in free if int(A[2 * p] != B[2 * p]) == (262 >> k & 1))
        free.remove(p)
        Q = [(u, v) for u, v in slots if u % 64 % 42 // 2 == p]
        assert len(Q) == 4
        for t in range(4):
            i, z = next(
                pair for pair in Q if A[pair[0]] == (-1) ** ((6 >> k & 1) ^ (t & 1))
            )
            Q.remove((i, z))
            g[i] = 4 * j + t
            g[z] = 4 * j + t + 64
    Y = [pair for pair in slots if pair[0] % 64 % 42 // 2 == 9]
    assert len(Y) == 4
    for t, (i, z) in enumerate(Y):
        assert A[i] == B[i] == -A[z]
        if A[i] != (1 if t else -1):
            i, z = z, i
        g[i] = 32 + t
        g[z] = 32 + t + 64
    W = [i for i in range(22, 42)]
    for j in range(20):
        i = next(i for i in W if int(A[i] != B[i]) == ((F ^ G) >> j & 1))
        W.remove(i)
        if A[i] != (-1) ** (F >> j & 1):
            i += 64
        g[i] = 44 + j
        g[i ^ 64] = 108 + j
    out = audit(g)
    special = past(60, "observations_spectra")["exchange"]["obstruction"]
    out["seven"] = [
        next(r for r in out["before_after"] if r[:2] == [i, j]) for i, j, *_ in special
    ]
    assert [r[-1] for r in out["seven"][3:5]] == [40, 42]
    out["D"] = rows
    out["G"] = sorted(Counter(h).items())
    return out


def lookup():
    a = past(61, "observations_lookup")
    one, two = a["codes"]
    P = sorted(one + two)
    names = set()
    pairs = set()
    for *_, charts in a["upper"]:
        for k, _, L, _ in charts:
            if k == 3:
                for j, _, A, _ in L:
                    row = {x % 858 for x in A} & set(P)
                    names |= row
                    pairs.update(combinations(sorted(row), 2))

    def code(Q):
        return tuple((x in Q) != (y in Q) for x, y in sorted(pairs))

    groups = []
    for p in P:
        if any(p in C for C in groups):
            continue
        C = {p}
        for _ in P:
            C.update(x for edge in pairs if C.intersection(edge) for x in edge)
        groups.append(sorted(C))
    allsets = Counter(code(Q) for Q in combinations(P, 5))
    allowed = past(62, "observations_tables")["lookup"]["preserve"]
    assert allowed == [list(Q) for Q in combinations(P, 5) if code(Q) == code(two)]
    observed = Counter(tuple(t in Q for t in sorted(names)) for Q in allowed)

    def replay(R, witness=False):
        paid = []
        for h, q, S, charts in a["upper"]:
            for k, T, L, log in charts:
                M = {}
                for j, _, A, target in L:
                    row = [min(k - 1, int(x % 858 in P) + int(x % 858 in R)) for x in A]
                    flip = any(x != y for x, y in zip(row, target, strict=True))
                    if flip:
                        paid.append([h, q, j])
                        row = [3 - x if x else 0 for x in row]
                    assert row == target
                    M[j] = row
                assert verify(M, S, k, T) == log
        return paid if witness else len(paid)

    hist = Counter(replay(R) for R in observed_subsets(P, names, observed))
    return {
        "components": groups,
        "names": sorted(names),
        "edges": sorted(pairs),
        "num": len(allsets),
        "sizes": sorted(Counter(allsets.values()).items()),
        "stock": len(allowed),
        "orientations": len(observed),
        "corrections": sorted(hist.items()),
        "example": [allowed[0], replay(allowed[0], True)],
        "class_index": sorted(allsets).index(code(two)),
    }


def observed_subsets(P, names, observed):
    for v in observed:
        yield [x for x, b in zip(sorted(names), v, strict=True) if b]


def run():
    return {"layout": first(), "lookup": lookup()}


if __name__ == "__main__":
    emit(run)
