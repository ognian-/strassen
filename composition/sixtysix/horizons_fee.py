"""Optimistic third flag after every ordered pair of first cells."""

import ctypes
import subprocess
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

from ..sixtyfour.horizons_flags import population
from ._write import emit

C = r"""
int sum[65536],good[65536],best[65536],leaf[65536],win[65536],pure[65536];
int oracle(int u,int v){int x=4523*v-(u==v?0:304*u);return x>0?x:0;}
int screen(int *raw,int *out){
 for(int i=1;i<65536;i++)best[i]=0;
 for(int k=0;k<36;k++) {
    int *u=raw+32*k;
    for(int i=1;i<65536;i++){
      int h=__builtin_ctz(i),j=i&(i-1);
      sum[i]=sum[j]+u[2*h];
      good[i]=good[j]+u[2*h+1];
      if(!k){
        leaf[i]=sum[i];win[i]=good[i];
        if(good[i]==sum[i])best[i]=4523*good[i];
      }else {
        int x=oracle(sum[i],good[i])+oracle(leaf[i]-sum[i],win[i]-good[i])-304*leaf[i];
        if(x>best[i])best[i]=x;
      }
    }
 }
 int n=0;
 for(int i=0;i<32768;i++)if(best[i]+best[i^65535]>10289*4523)out[n++]=i;
 return n;
}
"""


def run():
    groups, red = population()
    data = []
    with TemporaryDirectory() as d:
        path = Path(d) / "fee.so"
        subprocess.run(
            ["gcc", "-O3", "-march=native", "-fPIC", "-shared", "-xc", "-", "-o", path],
            text=True,
            input=C,
            check=True,
        )
        fn = ctypes.CDLL(str(path)).screen
        for a, b in combinations(range(5), 2):
            rows = (ctypes.c_int * (32 * 36))()
            for u, t in groups.items():
                slot = 2 * (4 * u[a] + u[b])
                for k in range(36):
                    if k and not (k - 1) % 7 + 1 >> u[(k - 1) // 7] & 1:
                        continue
                    rows[k * 32 + slot] += t
                    if u not in red:
                        rows[k * 32 + slot + 1] += t
            cand = (ctypes.c_int * 32768)()
            n = fn(rows, cand)
            print(a, b, n, flush=True)
            data.append([a, b, n, cand[: min(n, 10)]])
    return data


if __name__ == "__main__":
    emit(run)
