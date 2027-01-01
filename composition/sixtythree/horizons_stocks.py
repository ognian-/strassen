"""Five erasures by disjoint integral cuts and a ternary 3+2 check."""

import ctypes
from pathlib import Path
from subprocess import run as invoke
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtyone import horizons_stocks as S
from ._write import emit

_SCAN = r"""
#include <stdint.h>
#include <stdlib.h>
typedef uint64_t u;
typedef struct { u x,y; } plane;
typedef struct { int i,j,next; } item;
static inline plane add(plane a,plane b) {
    u p=~(a.x|a.y), q=~(b.x|b.y);
    return (plane){(a.x&q)|(b.x&p)|(a.y&b.y),(a.y&q)|(b.y&p)|(a.x&b.x)};
}
static inline u hash(plane a) {
    return (a.x * 0x9e3779b97f4a7c15ULL + a.y * 0x5dd8e54972cd58f5ULL)>>39;
}
int check(int n, int *group, plane *V, int *W) {
    int count=0, status=0;
    int *head=calloc(1<<20,sizeof(int));
    item *all=calloc(1+n*n,sizeof(item));
    u *marked=calloc(1<<19,sizeof(u));
    if(!head||!all||!marked) abort();
    for (int i=0;i<n;i++) for(int j=0;j<n;j++)
      if(i!=j && group[i]==group[j]) {
        plane t=add(V[i],(plane){V[j].y,V[j].x});
        u h=hash(t);
        marked[h>>6]|=1ULL<<(h&63);
        int a=h>>5;
        all[++count]=(item){i,j,head[a]};
        head[a]=count;
      }
    for(int i=0;i<n;i++) for(int j=i+1;j<n && group[j]==group[i];j++) {
        plane p=add(V[i],V[j]);
        for(int k=j+1;k<n && group[k]==group[i];k++) {
            plane q=add(p,V[k]);
            u h=hash(q);
            if(!((marked[h>>6]>>(h&63))&1)) continue;
            for(int t=head[h>>5];t;t=all[t].next) {
                int a=all[t].i,b=all[t].j;
                if (a==i||a==j||a==k||b==i||b==j||b==k) continue;
                plane v=add(q,V[b]);
                if (v.x==V[a].x && v.y==V[a].y) {
                    W[0]=i;W[1]=j;W[2]=k;W[3]=b;W[4]=a;
                    status=1; goto done;
                }
            }
        }
    }
done:
    free(head);free(all);free(marked);
    return status;
}
"""


def cuts(U):
    ends = np.flatnonzero(~np.any(np.cumsum(U, axis=0), axis=1)) + 1
    out = []
    start = 0
    for end in ends:
        loc = np.arange(start, end)
        # Split an integral cut into smaller cuts where row ordering allows.
        for h in (4, 3, 2, 1):
            blocks = [loc[j::h] for j in range(min(h, len(loc)))]
            if all(not U[idx].sum(0).any() for idx in blocks):
                out.extend(blocks)
                break
        start = end
    assert start == len(U)
    return out


def prove(h, record, core, fn):
    U, I = S.receiver(h)
    n = len(I)
    old = I + record["entrants"] + record["chosen"] + core["extra"]
    assert all(v["minimum"] for v in core["results"])
    groups = cuts(U)
    order = np.concatenate(groups)
    labels = np.array([i for i, G in enumerate(groups) for _ in G], np.int32)
    assert sorted(order) == list(range(len(U)))
    # Eliminate once on two entrants and 38 fixed mixtures of the entire stock.
    rng = np.random.default_rng(413)
    mix = rng.integers(-1, 2, size=(38, len(U)), dtype=np.int16)
    B = np.vstack([U[old[: n + 2]], mix @ U.astype(np.int16)]).astype(np.int16)
    Q = S.relations(B, n, 3)
    proj = Q[:, n + 2 :] @ mix
    proj[:, old[: n + 2]] += Q[:, : n + 2]
    assert not ((proj @ U.astype(np.int32)) % 3).any()
    C = proj[:, order] % 3
    keys = np.asarray([S.om.enc((C == i).T) for i in (1, 2)], dtype=np.uint64).T.copy()
    assert keys.shape == (len(U), 2)
    witness = np.zeros(5, np.int32)
    result = fn(len(U), labels.ctypes.data, keys.ctypes.data, witness.ctypes.data)
    assert not result, (n, order[witness])
    return {
        "n": n,
        "start": len(old),
        "new": sorted(set(range(len(U))) - set(old)),
        "cuts": [g.tolist() for g in groups],
        "triples": sum(len(g) * (len(g) - 1) * (len(g) - 2) // 6 for g in groups),
        "pairs": sum(len(g) * (len(g) - 1) for g in groups),
        "rankChecks": len(proj),
        "collision": bool(result),
        "fourLower": 2 + int(core["single"] < 2),
    }


def run():
    with TemporaryDirectory() as d:
        path = Path(d) / "syndromes.so"
        invoke(
            [
                "cc",
                "-O3",
                "-shared",
                "-fPIC",
                "-std=c99",
                "-x",
                "c",
                "-o",
                str(path),
                "-",
            ],
            input=_SCAN,
            text=True,
            check=True,
        )
        fn = ctypes.CDLL(str(path)).check
        fn.argtypes = [ctypes.c_int, *([ctypes.c_void_p] * 3)]
        data = S.old(60, "horizons")["integral"]["stocks"]
        base = S.old(62, "horizons_stocks")["stocks"]
        return [
            prove(p, q, b, fn)
            for p, (q, b) in enumerate(zip(data, base, strict=True), 6)
        ]


if __name__ == "__main__":
    emit(run)
