"""One order for weighted marks. Separate alphabets on a common selector."""

import subprocess
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory

from ..sixty.observations_divided import order, scale, subsets
from ..sixtyone.observations_digits import branch, claim, past, powers, purchase
from ._write import emit


def stock():
    archive = past(61, "observations_digits")
    systems = {}
    bills = Counter()
    for Z, multiplicity, *_ in archive["shared"]["strip"][::6]:
        for V in subsets(Z):
            systems[tuple(sorted(V))] = systems.get(tuple(sorted(V)), 0) + multiplicity
    T = (101, 141)
    for Z, mult in systems.items():
        terms = list(subsets(Z))
        costs = [
            ([scale(z, A) if z not in A else 100 for z in Z], [scale(x, A) for x in T])
            for A in terms
        ]
        for n in product([2, 4], repeat=len(Z)):
            prices = dict(zip(Z, n, strict=True))
            seq = order(prices)
            menu = []
            for A, (at, dist) in zip(terms, costs, strict=True):
                a = max([0] + [v - d for v, d in zip(n, at, strict=True)])
                menu.append((len(A), a + dist[0], a + dist[1]))
            goal = tuple(min(t[i] for t in menu) for i in [1, 2])
            opt = [min(t[0] for t in menu if t[i] == goal[i - 1]) for i in [1, 2]]
            joint = min(t[0] for t in menu if t[1:] == goal)
            assert max(opt) == joint
            A = tuple(sorted(seq[:joint]))
            assert menu[terms.index(A)][1:] == goal
            bills[joint, int(opt[0] != opt[1])] += mult
    deep = purchase([226, 116], [2, 1], T)
    assert deep["goal"] == (2, 1) and len(deep["stock"]) == 1 and len(deep["menu"]) == 2
    checks = [branch(t) for t in past(60, "observations_joint")]
    import json

    assert json.loads(json.dumps(checks)) == archive["branches"]
    return {
        "distinct": len(systems),
        "prices": [[*k, n] for k, n in sorted(bills.items())],
        "deeper": deep,
        "prefixes": [[t["root"], t["first_empty"], t["extended"][:2]] for t in checks],
    }


# Keep each 1024-bit truth table as sixteen words. Local rank over F2.
SOURCE = r"""
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef struct { uint64_t bits[16]; } V;
typedef struct { V row[1024]; } B;
static V Y[20][562];
static B P[20],G;
static int reduce(V t, int add) {
 for(int d=15;d>=0;--d) while (t.bits[d]){
   int h=d*64+63-__builtin_clzll(t.bits[d]);
   if(!G.row[h].bits[d]){
       if(add) G.row[h]=t;
       return 1;
   }
   for(int j=0;j<=d;++j)t.bits[j]^=G.row[h].bits[j];
 }
 return 0;
}
static void emit(void){
 int miss=0;
 for(int k=0;k<10;++k){
  V f={0};
  for(int j=0;j<1024;++j) if((j>>k)&1) f.bits[j/64]|=(uint64_t)1<<(j%64);
  miss |= reduce(f,0)<<k;
 }
 printf("%d ",miss);
}
int main(void){
 int n;
 if(scanf("%d",&n)!=1) return 1;
 for(int w=0;w<n;++w){
  for(int a=0;a<20;++a){
   memset(&G,0,sizeof G);
   for(int j=0;j<562;++j){
    for(int k=0;k<16;++k) if(scanf("%lx",&Y[a][j].bits[k])!=1)return 2;
    reduce(Y[a][j],1);
   }
   P[a]=G; emit();
  }
  for(int a=0;a<20;++a)for(int b=a+1;b<20;++b){
   G=P[a];
   for(int j=0;j<562;++j)reduce(Y[b][j],1);
   emit();
  }
  printf("\n");
 }
 return 0;
}
"""


def rows(tails, lows):
    # Reuse the Python monomial construction. One set of tables per run.
    mask = (1 << 64) - 1
    yield str(len(tails))
    for w, *_ in tails:
        for q in lows:
            Y = powers(w, q, True)
            assert len(Y) == 562
            for y in Y:
                yield " ".join(f"{(y >> (64 * k)) & mask:x}" for k in range(16))


def run():
    data = past(60, "observations_tail")
    lows = data["extension"]
    tails = past(61, "observations_digits")["tails"]
    assert sum(len(t[1]) for t in tails) == 160
    with TemporaryDirectory() as d:
        exe = Path(d) / "rank"
        subprocess.run(
            ["cc", "-xc", "-std=c11", "-O3", "-", "-o", exe],
            input=SOURCE,
            text=True,
            check=True,
        )
        packed = "\n".join(rows(tails, lows))
        raw = subprocess.check_output([exe], input=packed, text=True).splitlines()
    results = []
    for (w, _obs, pair, full), line in zip(tails, raw, strict=True):
        bits = list(map(int, line.split()))
        assert len(bits) == 210 and all(bits[:20])
        assert claim(w, lows[:2], True)[-1][-1] == bits[20]
        assert claim(w, lows[:2], False)[-1][-1] == 0
        assert pair[-1][-1] == full[-1][-1] == 0
        results.append(
            [
                bits[:20],
                sorted(Counter(bits[20:]).items()),
                [
                    x
                    for x, v in zip(combinations(lows, 2), bits[20:], strict=True)
                    if not v
                ],
            ]
        )
    return {"factor": stock(), "lows": lows, "tail": results}


if __name__ == "__main__":
    emit(run)
