"""One more exact legal question before granting the free oracle."""

import ctypes
import subprocess
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftynine.addressjets import old
from ..sixtyfour.horizons_flags import population
from ._write import emit
from .horizons_fee import C

D = r"""
typedef unsigned __int128 W;
typedef unsigned long long U;
static int lut[13][256];
static W masks[35],clean;
#define N 131072
static W code[6][N];
static int gain[6][N];
static inline int mass(W h){
 int n=0;
 for(int k=0;k<13&&h;k++,h>>=8)n+=lut[k][h&255];
 return n;
}
int bound(W h,int k){
 W g=h&clean;
 if(!g)return 0;
 int pos=(((U)h+(U)(h>>64)*771721377635539199ULL)*12142822719799359841ULL)>>47;
 if(code[k][pos]==h)return gain[k][pos];
 int win=4523*mass(g), cost=304*mass(h),res=0;
 if(h==g)res=win;
 else if(win>cost){
    if(k==1)res=win-cost;
    else for(int i=0;i<35;i++){
       W x=h&masks[i];
       if(!x||x==h)continue;
       int z=bound(x,k-1)+bound(h^x,k-1)-cost;
       if(z>res)res=z;
       if(res+cost==win)break;
    }
 }
 code[k][pos]=h;gain[k][pos]=res;
 return res;
}
void setup(U* v,int *wt){
 for(int i=0;i<35;i++)masks[i]=(W)v[2*i]|((W)v[2*i+1]<<64);
 clean=(W)v[70]|((W)v[71]<<64);
 for(int j=0;j<13;j++)for(int x=1;x<256;x++)
  lut[j][x]=lut[j][x&(x-1)]+wt[8*j+__builtin_ctz(x)];
}
int total(U a,U b,int k){
 W h=(W)a|((W)b<<64);
 return bound(h,k)+bound(h^(((W)1<<104)-1),k);
}
"""


def run():
    groups, red = population()
    v = sorted(groups)
    w = [groups[z] for z in v]
    mask = sum(1 << j for j, t in enumerate(v) if t not in red)
    tests = [
        sum(1 << j for j, t in enumerate(v) if k >> t[c] & 1)
        for c in range(5)
        for k in range(1, 8)
    ]
    out = []
    with TemporaryDirectory() as d:
        path = Path(d) / "fee.so"
        subprocess.run(
            ["gcc", "-O3", "-march=native", "-fPIC", "-shared", "-xc", "-", "-o", path],
            text=True,
            input=C + D,
            check=True,
        )
        lib = ctypes.CDLL(str(path))
        fn = lib.screen
        assert len(w) == 104
        lib.setup(
            (ctypes.c_uint64 * 72)(*(z for x in tests + [mask] for z in [x, x >> 64])),
            (ctypes.c_int * 104)(*w),
        )
        lib.total.argtypes = [ctypes.c_uint64, ctypes.c_uint64, ctypes.c_int]
        prior = old(66, "horizons_fee")
        for p, (a, b) in enumerate(combinations(range(5), 2)):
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
            assert n == prior[p][2]
            left = [
                (c, sum(1 << j for j, t in enumerate(v) if c >> (4 * t[a] + t[b]) & 1))
                for c in cand[:n]
            ]
            stats = []
            for k in (3, 4, 5):
                keep = []
                for c, h in left:
                    if lib.total(h, h >> 64, k) > 4523 * 10289:
                        keep.append((c, h))
                stats.append(len(keep))
                left = keep
                if not left:
                    break
            print(a, b, n, stats, flush=True)
            out.append([a, b, n, stats, [x for x, y in left]])
    return out


if __name__ == "__main__":
    emit(run)
