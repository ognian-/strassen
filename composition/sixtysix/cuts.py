"""Three direct withdrawals and the exact fixed-core neighborhoods at 86 and 87."""

from collections import Counter, defaultdict
from functools import reduce
from itertools import combinations
from operator import and_
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtyfive.exchange import (
    ADVANCED,
    WORDS,
    bits,
    check_prime,
    coefficients,
    mask,
    solve,
)
from ..sixtythree.survive import array
from ..sixtytwo.issued_pairs import read
from ._write import emit


def released(extra):
    base = [w[1:] for w in ADVANCED] + ["o0123", "o4567", *extra]
    cols = solve([mask(w) for w in base])[1]
    H = [sum((q >> j & 1) << i for i, q in enumerate(cols)) for j in range(80)]
    Y = coefficients(base)
    buckets = defaultdict(list)
    for i, j in combinations(range(80), 2):
        buckets[H[i] ^ H[j]].append((i, j))
    U = ((1 << 910) - 1) ^ sum(1 << WORDS.index(w) for w in base)
    required = defaultdict(list)
    singles = defaultdict(list)
    three = {}
    for F in buckets.values():
        for (i, j), (k, l) in combinations(F, 2):
            if k <= j:
                continue
            R = Y[i] ^ Y[j] ^ Y[k] ^ Y[l]
            V = [i, j, k, l]
            for a in V:
                singles[a].append(R)
            for pair in combinations(V, 2):
                required[pair].append(R)
            for Z in combinations(V, 3):
                three[Z] = R
    pairmask = {p: reduce(and_, required[p], U) for p in combinations(range(80), 2)}
    count = Counter()
    witnesses = []
    for S in combinations(range(80), 3):
        i, j, k = S
        A = pairmask[i, j] & pairmask[i, k] & pairmask[j, k]
        if S not in three and A.bit_count() >= 2:
            count["79_pairs"] += 1
            for a0 in bits(A):
                A ^= 1 << a0
                B0 = A
                for P0 in (singles[i], singles[j], singles[k]):
                    if not B0:
                        break
                    for v0 in P0:
                        if not (v0 >> a0) & 1:
                            B0 &= v0
                        if not B0:
                            break
                count["79_remaining"] += B0.bit_count()
        if i < 72:
            continue
        L = required[i, j] + required[i, k] + required[j, k]
        P = singles[i] + singles[j] + singles[k]
        pool = U & three.get(S, U)
        count["trials"] += 1
        for a in bits(pool):
            pool ^= 1 << a
            X = 1 << a
            B = pool
            for M in L:
                if not X & M:
                    B &= M
                    if B.bit_count() < 2:
                        break
            if B.bit_count() < 2:
                continue
            left = [M for M in L if M & X]
            alone = [M for M in P if not M & X]
            for b in bits(B):
                B ^= 1 << b
                z = 1 << b
                C = B
                for T in (left, alone):
                    if not C:
                        break
                    for M in T:
                        if not z & M:
                            C &= M
                            if not C:
                                break
                for c in bits(C):
                    count["four"] += 1
                    W = [w for h, w in enumerate(base) if h not in S] + [
                        WORDS[a],
                        WORDS[b],
                        WORDS[c],
                    ]
                    if check_prime(W, 2) == [70, []]:
                        witnesses.append([S, [a, b, c], check_prime(W, 3)])
    return {"counts": dict(count), "passes": witnesses}


ENGINE = r"""
#include<cstdio>
using U=unsigned long long;
U zero[15],one[15],lack[910][35],hit[2219][15];
void trial(){
  int n;scanf("%d",&n);
  U z[35]={};int chosen[910]={};
  for(int i=0;i<n;i++){
    int t;scanf("%d",&t);chosen[t]=1;
    for(int q=0;q<35;q++)z[q]=i?(z[q]&lack[t][q]):lack[t][q];
  }
  long long total=0,exact=0,miss=0;
  for(int i=0;i<910;i++)if(!chosen[i])for(int j=i+1;j<910;j++)if(!chosen[j]){
    total++;
    for(int u=0;u<15;u++)zero[u]=one[u]=~0ULL;
    for(int q=0;q<35;q++){
      U r=z[q]&lack[i][q]&lack[j][q];
      while(r){
        U *p=hit[64*q+__builtin_ctzll(r)]; U any=0;
        for(int u=0;u<15;u++){
          one[u]=(one[u]&p[u])|zero[u];zero[u]&=p[u];any|=one[u];
        }
        if(!any)goto done;
        r&=r-1;
      }
    }
    for(int k=j+1;k<910;k++)if(!chosen[k]){
       if(zero[k/64]>>(k%64)&1)exact++;
       else if(one[k/64]>>(k%64)&1)miss++;
    }
    done:;
  }
  printf("%lld %lld %lld\n",total,exact,miss);
}
int main(){
  char a[2220];
  for(int i=0;i<910;i++){
    scanf("%s",a);
    for(int j=0;j<2219;j++)
      if(a[j]=='1')hit[j][i/64]|=1ULL<<(i%64);
      else lack[i][j/64]|=1ULL<<(j%64);
  }
  int n;scanf("%d",&n);while(n--)trial();
}
"""


def repair():
    names, M, _ = array()
    H = [names.index(u) for u in ["5416", "5723", "o0147", "1204", "6324", "3126"]]
    assert (~M[H].any(0)).sum() == 2
    cores = [p for n in (2, 3) for p in combinations(H, n)]
    with TemporaryDirectory() as d:
        path = Path(d) / "cuts"
        check_output(
            ["g++", "-x", "c++", "-", "-O3", "-march=native", "-o", path],
            text=True,
            input=ENGINE,
        )
        stream = b"\n".join(w.tobytes() for w in M.astype(np.uint8) + 48)
        stream += (
            "\n"
            + str(len(cores))
            + "\n"
            + "\n".join(" ".join(map(str, [len(p), *p])) for p in cores)
            + "\n"
        ).encode()
        out = check_output([path], input=stream).splitlines()
    result = [[list(p), *map(int, r.split())] for p, r in zip(cores, out, strict=True)]
    print(result, flush=True)
    return result


def run():
    data = [released(t) for t in read("uneven", 64)["valid"][1]]
    print(data, flush=True)
    return {"three": data, "signed": repair()}


if __name__ == "__main__":
    emit(run)
