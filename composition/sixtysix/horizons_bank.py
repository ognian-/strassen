"""Simultaneous paid words, signed cap obstruction and plane damage."""

import ctypes
import subprocess
from itertools import combinations, product
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory

from pysat.card import CardEnc
from pysat.solvers import Solver

from ..fiftynine.addressjets import old
from ..sixtyfive.horizons_polar import P, planes, price
from ._write import emit


def damage():
    U = planes(P.R, 64)
    W = [8 * i + k for i, R in enumerate(U, 1) for k in range(8) if k not in R]
    lines = [
        [-a, -b, -c]
        for a, b, c in combinations(range(1, 29), 3)
        if W[a - 1] ^ W[b - 1] ^ W[c - 1] == 0
    ]
    with Solver(
        bootstrap_with=lines + CardEnc.atleast(list(range(1, 29)), 17).clauses
    ) as S:
        assert not S.solve()
    examples = []
    for T in [
        [1, 2, 3, 4, 5, 6, 7, 8, 13, 14, 15, 16, 25, 26, 27, 28],
        [2, 3, 6, 7, 11, 12, 14, 15, 18, 20, 22, 24, 25, 26, 27, 28],
    ]:
        V = [W[i - 1] for i in T]
        K = [tuple(j for j in range(8) if 8 * i + j not in V) for i in P.R]
        assert price(K) == 4
        revived = [
            price(
                [tuple(j for j in row if i * 8 + j != v) for i, row in enumerate(K, 1)]
            )
            for v in W
            if v not in V
        ]
        assert revived == [2] * 12
        examples.append([V, revived])
    return [len(lines), examples]


C = r"""
#include <stdint.h>
typedef uint64_t U;
int look(int n,int d,int m,U *tab,U *a,U *b,int fix,long* ans){
 int w=(m+63)/64,v=(n*(n-1)/2+63)/64;
 U seen[w],cover[w],need[w],pair[v];
 for(int i=0;i<n-5;i++)for(int j=i+1;j<n-4;j++){
  if(fix&&(i!=0||j!=1))continue;
  for(int k=j+1;k<n-3;k++){
   for(int h=0;h<w;h++)seen[h]=tab[i*w+h]|tab[j*w+h]|tab[k*w+h];
   U miss=~((tab[i*w]&tab[j*w])|(tab[i*w]&tab[k*w])|(tab[j*w]&tab[k*w]))&((1ULL<<d)-1);
   for(int l=k+1;l<n-2;l++){
    ans[0]++;
    int len=(n-l-1)*(n-l-2)/2,ct=(len+63)/64;
    for(int h=0;h<ct;h++)pair[h]=~0ULL;
    if(len%64)pair[ct-1]=(1ULL<<(len%64))-1;
    U twice=miss&~(seen[0]|tab[l*w]);
    for(int h=0;h<w&&ct;h++){
      U r=~(seen[h]|tab[l*w+h]);
      if(h+1==w&&m%64)r&=(1ULL<<(m%64))-1;
      if(!h)r|=miss&~(seen[h]&tab[l*w+h]);
      for(;r&&ct;r&=r-1){
        int idx=64*h+__builtin_ctzll(r);
        U *p=(idx<d&&(twice>>idx&1)?b:a)+idx*v;
        for(int z=0;z<ct;z++)pair[z]&=p[z];
        while(ct&&!pair[ct-1])ct--;
      }
    }
    if(ct){ans[1]=i;ans[2]=j;ans[3]=k;ans[4]=l;ans[5]=64*(ct-1)+__builtin_ctzll(pair[ct-1]);return 1;}
   }
  }
 }
 return 0;
}
"""


def stocks(check):
    import numpy as np

    out = []
    for R in old(65, "horizons_stocks"):
        N = len(R["spares"])
        D = R["double"]
        W = D + [x for x, v in R["single"]]
        # For the larger board the opening pair is compulsory in this comparison.
        locked = N > 100
        x, y = np.triu_indices(N, 1)
        x, y = x[::-1], y[::-1]
        h = np.array([[(v >> i) & 1 for v in W] for i in range(N)], dtype="uint8")

        def pack(A):
            k = (A.shape[1] + 63) // 64
            return np.packbits(
                np.pad(A, ((0, 0), (0, 64 * k - A.shape[1]))), axis=1, bitorder="little"
            )

        a = pack(h)
        b = np.zeros((len(W), 8 * ((len(x) + 63) // 64)), dtype="uint8")
        c = np.zeros_like(b[: len(D)])
        for k, r in enumerate(h.T):
            p, q = r[x], r[y]
            z = np.packbits(p | q, bitorder="little")
            b[k, : len(z)] = z
            if k < len(D):
                c[k, : len(z)] = np.packbits(p & q, bitorder="little")
        ans = np.zeros(6, dtype="int64")
        found = check(
            N,
            len(D),
            len(W),
            *(ctypes.c_void_p(t.ctypes.data) for t in (a, b, c)),
            int(locked),
            ctypes.c_void_p(ans.ctypes.data),
        )
        n, *ids, k = map(int, ans)
        if found:
            ids.extend([int(x[k]), int(y[k])])
            mask = sum(1 << i for i in ids)
            assert all(
                (mask & v).bit_count() >= 1 + int(j < len(D)) for j, v in enumerate(W)
            )
        else:
            assert n == (comb(N - 4, 2) if locked else comb(N - 2, 4))
        out.append([N, locked, n, ids if found else None])
    return out


def cap():
    # F_27, X^3=X+1.
    def add(a, b):
        return tuple((x + y) % 3 for x, y in zip(a, b, strict=True))

    def point(a):
        u, v, w = a
        return (
            *a,
            (u * u + 2 * v * w) % 3,
            (2 * u * v + 2 * v * w + w * w) % 3,
            (2 * u * w + v * v + w * w) % 3,
        )

    V = [point(x) for x in product(range(3), repeat=3)]
    rows = [add(x, y) for x, y in combinations(V, 2)] + [add(x, x) for x in V]
    assert len(set(rows)) == len(rows)
    return [V, len(rows)]


def run():
    with TemporaryDirectory() as d:
        path = Path(d) / "cover.so"
        subprocess.run(
            ["gcc", "-O3", "-march=native", "-fPIC", "-shared", "-xc", "-", "-o", path],
            text=True,
            input=C,
            check=True,
        )
        st = stocks(ctypes.CDLL(str(path)).look)
    print(st, flush=True)
    return {"purchases": st, "caps": cap(), "omissions": damage()}


if __name__ == "__main__":
    emit(run)
