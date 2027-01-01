"""Five additional Catalan purchases. Exclusions from real installed binary words."""

import ctypes
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from ..sixtyone import horizons_stocks as S
from ._write import emit

C = r"""
#include <stdint.h>
#include <string.h>
typedef uint64_t U;
/* Pair bits in decreasing order of smaller endpoint. For fixed i,j,k
   valid closing bits form one initial interval. Input rows start with
   the double demands, then serve as single demands. */
int test(int n,int d,int m, unsigned char *cover,U *one,U *two,long *out){
  int w=(n*(n-1)/2+63)/64;
  U alive[w];
  int unhit[m],need[m];
  for(int i=0;i<n-4;i++) for(int j=i+1;j<n-3;j++){
    int u=0;
    for(int h=0;h<m;h++){
      int k= (h<d)+1-cover[i*m+h]-cover[j*m+h];
      if(k>0)unhit[u]=h,need[u++]=k;
    }
    for(int k=j+1;k<n-2;k++){
      out[0]++;
      int b=(n-k-1)*(n-k-2)/2, len=(b+63)/64;
      memset(alive,255,8*len);
      if(b%64)alive[len-1]=(1ULL<<(b%64))-1;
      for(int l=0;l<u&&len;l++){
        int h=unhit[l], r=need[l]-cover[k*m+h];
        if(!r) continue;
        U* row = r==1?one+w*h:two+w*h;
        for(int p=0;p<len;p++)alive[p]&=row[p];
        while(len && !alive[len-1])len--;
      }
      if(len){
         out[1]=i;out[2]=j;out[3]=k;
         out[4]=64*(len-1)+__builtin_ctzll(alive[len-1]);
         return 1;
      }
    }
  }
  return 0;
}
"""


def screen(test, n, D, F):
    i, j = np.triu_indices(n, 1)
    i, j = i[::-1], j[::-1]
    total = len(D) + len(F)
    rows = D + F
    hits = np.array([[(w >> u) & 1 for w in rows] for u in range(n)], dtype=np.uint8)
    width = (len(i) + 63) // 64
    one = np.zeros((total, width * 8), dtype=np.uint8)
    two = np.zeros((len(D), width * 8), dtype=np.uint8)
    for k, H in enumerate(hits.T):
        a, b = H[i], H[j]
        p = np.packbits(a | b, bitorder="little")
        one[k, : len(p)] = p
        if k < len(D):
            two[k, : len(p)] = np.packbits(a & b, bitorder="little")
    out = np.zeros(5, dtype=np.int64)
    found = test(
        n,
        len(D),
        total,
        *(q.ctypes.data_as(ctypes.c_void_p) for q in (hits, one, two, out)),
    )
    seen, a, b, c, p = map(int, out)
    if found:
        T = [a, b, c, int(i[p]), int(j[p])]
        assert T == sorted(set(T))
        Y = sum(1 << j for j in T)
        assert all(
            (u & Y).bit_count() >= 1 + int(j < len(D)) for j, u in enumerate(rows)
        )
        return [seen, T]
    assert seen == (n - 2) * (n - 3) * (n - 4) // 6
    return [seen, None]


def load(h):
    ledger = S.old(60, "horizons")["integral"]["stocks"][h - 6]
    old = S.old(64, "horizons_stocks")[h - 6]
    board, basis = S.receiver(h)
    active = basis + ledger["entrants"] + ledger["chosen"]
    spare = old["spares"]
    assert sorted(active + spare) == list(range(len(board)))
    r = len(active) - len(basis)
    rel = S.relations(board[active + spare].astype(np.int16), len(basis), 2)
    assert np.array_equal(rel[:, len(basis) :], np.eye(len(rel)))
    sig = [
        int.from_bytes(q, "little")
        for q in np.packbits(rel[:, : len(active)].T % 2, axis=1, bitorder="little")
    ]

    def word(v):
        z = 0
        for k in v:
            z ^= sig[k]
        assert z & ((1 << r) - 1) == 0
        return z >> r

    D = [word(v) for v in S.old(62, "horizons_stocks")["stocks"][h - 6]["ties"]]
    assert D == old["double"]
    words = {q: v for q, v in old["single"]}
    assert all(word(v) == q for q, v in words.items())
    # Sample more exact supports. A hash collision can only lose a witness.
    x, y = np.triu_indices(len(active), 1)
    s = np.array([a & ((1 << r) - 1) for a in sig], dtype=np.uint64)
    both = s[x] ^ s[y]
    m = (1 << min(22, r)) - 1
    v = np.full(m + 1, -1, np.int32)
    v[both & m] = np.arange(len(x), dtype=np.int32)
    for i in range(len(active)):
        goals = both ^ s[i]
        t = v[goals & m]
        for j in np.flatnonzero(both[t] == goals):
            k = t[j]
            w = [i, int(x[j]), int(y[j]), int(x[k]), int(y[k])]
            if k >= 0 and len(set(w)) == 5:
                words.setdefault(word(w), sorted(w))
        if len(words) >= 1250:
            break
    return spare, D, sorted(words.items(), key=lambda z: (z[0].bit_count(), z[0]))


def run():
    data = []
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "five.so"
        subprocess.run(
            ["gcc", "-O3", "-march=native", "-shared", "-fPIC", "-xc", "-", "-o", path],
            check=True,
            text=True,
            input=C,
        )
        test = ctypes.CDLL(str(path)).test
        for h in range(6, 9):
            spare, D, F = load(h)
            print(h, len(spare), len(F), flush=True)
            out = screen(test, len(spare), D, [q for q, v in F])
            print(h, out, flush=True)
            data.append(
                {"board": h, "double": D, "single": F, "five": out, "spares": spare}
            )
    return data


if __name__ == "__main__":
    emit(run)
