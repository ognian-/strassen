"""Pay lies and renewals on both rival explanations of the late probe answers."""

import subprocess
from functools import cache
from itertools import combinations, pairwise, product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtyone import movement_nineteen as p
from ..sixtytwo import movement_fifth as old
from ._write import emit

A = p.W + (2, 11)
B = p.W + (10, 11)
LAST = (0, 1, 4, 2, 11)


def pack(a):
    return (a.astype(np.uint64) << (np.arange(a.shape[1], dtype=np.uint64) * 4)).sum(
        axis=1
    )


def unpack(v, n=16):
    return ((v[:, None] >> (np.arange(n, dtype=np.uint64) * 4)) & 15).astype(np.uint8)


def joint(seq, j):
    pairs = old.intervals(seq, j)
    words = {}
    z = [p.C[w][j] for w in seq]
    for u, v, x, y in pairs:
        banned = set(range(u + 1, v)) | set(range(x + 1, y))
        # A third disjoint equal interval cannot fit in eight deletions.
        assert not any(
            z[r] == z[s] and len(banned) + s - r - 1 <= 8
            for r, s in combinations(range(y, 21), 2)
        )
        for extra in combinations(
            sorted(set(range(21)) - banned - {u, v, x, y}), 8 - len(banned)
        ):
            deleted = tuple(sorted(banned | set(extra)))
            truths = sorted(set(range(21)) - set(deleted))
            moves = tuple((r, s) for r, s in pairwise(truths) if z[r] != z[s])
            assert len(moves) == 10 and deleted not in words
            words[deleted] = (truths[0], moves)
    return words


PACKER = r"""
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <vector>
#include <cstdint>
using namespace std;
using K=uint64_t;
int inv(int a){
    for(int i=1;i<=12;++i)if(i*a%13==1)return i;
    assert(false);
    return 0;
}
void profile();
int main(int argc,char** argv){
    if(argc>1){profile();return 0;}
    vector<K> out;
    out.reserve(30000000);
    int q[16][4];
    for(auto &row:q)for(int &x:row)assert(scanf("%d",&x)==1);
    int a,b,z,gap;
    while(scanf("%d%d%d%d",&a,&b,&z,&gap)==4){
        int n=0,step[16]={};
        for(int i=0;i<10;++i){
            int j,v;
            assert(scanf("%d%d",&j,&v)==2);
            if(j<16)step[j]=v,++n;
        }
        vector<K> choices[2];
        for(int paid=gap;;paid=(paid-1)&gap){
            if(__builtin_popcount(paid)<=4 && __builtin_popcount(gap^paid)<=4){
                K k=0;
                for(int i=0;i<16;++i)if((paid>>i)&1)k|=K(15)<<(4*i);
                choices[paid&1].push_back(k);
            }
            if(!paid)break;
        }
        for(int who=0;who<(1<<n);++who){
            if(__builtin_popcount(who)>5 || n-__builtin_popcount(who)>5)continue;
            int g=1,h=z,p=0,L[16],R[16];
            for(int i=0;i<16;++i){
                if(step[i]){
                    if((who>>(p++))&1)h=g*step[i]%13;
                    else g=h*inv(step[i])%13;
                }
                L[i]=g*q[i][a]%13;
                R[i]=h*q[i][b]%13;
            }
            for(int j:{0,1})if(!choices[j].empty()){
                int v=inv(j?R[0]:L[0]);
                K l=0,r=0;
                for(int i=0;i<16;++i){
                    l|=K(v*L[i]%13)<<(4*i);
                    r|=K(v*R[i]%13)<<(4*i);
                }
                for(K k:choices[j])out.push_back(l^((l^r)&k));
            }
        }
    }
    sort(out.begin(),out.end());
    out.erase(unique(out.begin(),out.end()),out.end());
    fwrite(out.data(),sizeof(K),out.size(),stdout);
}
"""


def generate(exe):
    seq = A + LAST
    rows = [str(v) for x in A for v in p.Q[x]]
    stats = []
    for j, (a, b) in enumerate(p.RIVALS):
        words = joint(seq, j)
        trials = 0
        for deleted, (head, moves) in words.items():
            mask = sum(1 << d for d in deleted if d < 16)
            for epochs in product(*(range(r + 1, s + 1) for r, s in moves)):
                trials += 1
                rows.extend(map(str, (a, b, p.C[seq[head]][j], mask)))
                for t, (_, s) in zip(epochs, moves, strict=True):
                    rows.extend(map(str, (t, p.C[seq[s]][j])))
        stats.append([len(words), trials])
    words = np.frombuffer(
        subprocess.check_output([exe], input=" ".join(rows).encode()), dtype=np.uint64
    )
    assert len(words) == 4651772
    return words, stats


def profile(Y, word):
    H = p.prefix_states(Y, p.Q, 5, word)
    T = np.empty((6, 5, 5, 13), object)
    T.fill(0)
    for j, (a, b) in enumerate(p.RIVALS):
        for e in range(5):
            for s in range(5 - e):
                R = T[j, s, e]
                for ds in range(s + 1):
                    for de in range(e + 1):
                        L = H[a][5 - ds][4 - de]
                        M = H[b][5 - s + ds][4 - e + de]
                        if not any(L) or not any(M):
                            continue
                        for g, x in enumerate(L, 1):
                            if not x:
                                continue
                            inv = pow(g, -1, 13)
                            for h, y in enumerate(M, 1):
                                if y:
                                    R[h * inv % 13] |= x & y
                R[0] = np.bitwise_or.reduce(R)
    return T


def survivors(Y, w, menu, tally):
    T = profile(Y, w)
    live = (1 << len(Y)) - 1
    for i, m in enumerate(menu):
        live &= p.residual(T, m)
        tally[i] += live.bit_count()
    bound = p.fixed_impossible(T, 21 - len(w))
    tally[-1] += bound.bit_count()
    assert not (bound & ~live)
    return p.select(Y, live)


FAST = r"""
using Mask=K __attribute__((vector_size(32)));
struct Event {int j,s,e,v;};
K readInt(){K x;assert(fread(&x,8,1,stdin)==1);return x;}
void profile(){
    int D=readInt(),size=21-D,J=readInt();
    int Q[21][4],C[14][6];
    for(int k=0;k<size;k++) for(int &x:Q[k])x=readInt();
    for(auto &r:C)for(int &x:r)x=readInt();
    vector<vector<Event>> tests(J);
    vector<vector<int>> word(J,vector<int>(D));
    for(int k=0;k<J;k++) {
        auto &row=tests[k];
        for(auto &x:word[k])x=readInt();
        int n=readInt();
        for(int i=0;i<n;++i){
            Event z;
            z.j=readInt();z.s=readInt();z.e=readInt();z.v=readInt();
            row.push_back(z);
        }
    }
    unsigned char Y[256*21]={};
    while(int t=fread(Y,size,256,stdin)){
        Mask H[4][6][5][12];
        Mask out[21][13]={},live={};
        for(int i=0;i<t;i++){
            live[i/64]|=K(1)<<(i%64);
            for(int j=0;j<size;++j)
                out[j][Y[i*size+j]][i/64]|=K(1)<<(i%64);
        }
        for(int a=0;a<4;a++){
            auto &D=H[a];
            for(auto &s:D) for(auto &e:s) for(auto &v:e)v=~Mask{};
            for(int j=0;j<size;++j){
                Mask eq[12];
                for(int g=0;g<12;g++)eq[g]=out[j][Q[j][a]*(g+1)%13];
                Mask all[6][5]={};
                for(int s=0;s<5;++s)for(int e=0;e<5;++e)
                    for(auto &v:D[s][e])all[s][e]|=v;
                for(int s=5;s>=0;--s) for(int e=4;e>=0;--e) {
                    Mask reset=s?all[s-1][e]:Mask{};
                    Mask free=s&&e?all[s-1][e-1]:Mask{};
                    for(int g=0;g<12;g++){
                        auto &v=D[s][e][g];
                        v=((v|reset)&eq[g]) | (e?(D[s][e-1][g]|free):Mask{});
                    }
                }
            }
        }
        Mask T[6][5][5][13]={};
        int j=0;
        for(int a=0;a<4;++a)for(int b=a+1;b<4;++b,++j){
            for(int s=0;s<D;++s)for(int e=0;e<D-s;++e){
                auto &R=T[j][s][e];
                for(int i=0;i<=s;++i)for(int l=0;l<=e;++l){
                    auto &L=H[a][5-i][4-l];
                    auto &M=H[b][5-s+i][4-e+l];
                    for(int g=1;g<=12;g++){
                        auto x=L[g-1];
                        if(!(x[0]|x[1]|x[2]|x[3]))continue;
                        for(int h=1;h<=12;h++) R[h*inv(g)%13]|=x&M[h-1];
                    }
                }
                for(int v=1;v<=12;++v)R[0]|=R[v];
            }
        }
        Mask forbid[5][14]={};
        for(int i=D-1;i>=0;i--)for(int a=0;a<14;a++){
            auto &x=forbid[i][a];
            if(i<D-1)x=forbid[i+1][a];
            for(int j=0;j<6;j++)x|=T[j][D-1-i][i][C[a][j]];
        }
        unsigned short taken[256];
        fill(taken,taken+t,J+14);
        for(int k=0;k<J+14 && (live[0]|live[1]|live[2]|live[3]);k++){
            Mask go=live;
            if(k<J){
                for(int l=0;l<D;l++)go&=~forbid[l][word[k][l]];
                if(!(go[0]|go[1]|go[2]|go[3]))continue;
                for(auto &z:tests[k])go&=~T[z.j][z.s][z.e][z.v];
            }else go&=~forbid[0][k-J];
            live^=go;
            for(int r=0;r<4;++r)for(K a=go[r];a;a&=a-1)
                taken[r*64+__builtin_ctzll(a)]=k;
        }
        fwrite(taken,2,t,stdout);
    }
}
"""


def events(seq):
    # All choices of e deleted positions. Include the first required switch.
    found = set()
    n = len(seq)
    for j in range(6):
        for e in range(n):
            for v in combinations([p.C[i][j] for i in seq], n - e):
                s = sum(a != b for a, b in pairwise(v))
                if s + e < n - 1:
                    found.add((j, s, e, v[0]))
                    found.add((j, s + 1, e, 0))
    return sorted(found)


@cache
def menus(d):
    # Order matters only for minimizing the number of cases sent to feedback.
    def rows(u):
        if len(u) == d:
            if d < 5 or sum(len({p.C[i][j] for i in u}) == 5 for j in range(6)) >= 2:
                yield u
            return
        for i in range(14):
            if d < 4 or all(
                all(x != y for x, y in zip(p.C[i], p.C[v], strict=True)) for v in u[-2:]
            ):
                yield from rows(u + (i,))

    first = (LAST, *p.FIVES) if d == 5 else (p.THREES if d == 3 else ())
    # Spread opening settings across the front of the deterministic list.
    sub = tuple(dict.fromkeys((*first, *sorted(rows(()), key=lambda q: q[::-1]))))
    head = [v for u in p.C for v in u]
    for seq in sub:
        row = events(seq)
        head.extend(seq)
        head.append(len(row))
        head.extend(v for record in row for v in record)
    return sub, np.array(head, dtype=np.uint64).tobytes()


def fast(exe, Y, w, log):
    d = 21 - len(w)
    menu, footer = menus(d)
    m = len(menu)
    head = [d, m, *[v for x in w for v in p.Q[x]]]
    hdr = np.array(head, dtype=np.uint64).tobytes() + footer
    count = np.frombuffer(
        subprocess.check_output([exe, "p"], input=hdr + Y.tobytes()), dtype=np.uint16
    )
    assert len(count) == len(Y) and count.max() <= m + 14
    hist = np.bincount(count, minlength=m + 15)
    if w == A:
        assert hist[0] == 0
    if d == 5:
        every = max(1, len(Y) // 600)
        sample = Y[::every]
        sizes = [0] * 13
        survivors(sample, w, menu[:12], sizes)
        assert sizes[:-1] == [
            int(np.count_nonzero(count[::every] >= j)) for j in range(1, 13)
        ]
    leaves = int(sum(hist[m:]))
    unhandled = int(hist[m + 14])
    if d == 2 or leaves > 72000:
        unhandled = leaves
    print("tree", w[14:], len(Y), m, leaves, unhandled, flush=True)
    log.append(
        {
            "word": w[14:],
            "size": len(Y),
            "menus": m,
            "settled": len(Y) - leaves,
            "first": [[menu[j], int(hist[j])] for j in np.nonzero(hist[:m])[0]],
            "follow": hist[m:].tolist(),
            "left": unhandled,
            "sample": Y[count >= m][:6].tolist(),
            "blocked": Y[count == m + 14][:6].tolist(),
        }
    )
    if unhandled == leaves:
        return unhandled
    for i in range(14):
        if hist[m + i]:
            sub = Y[count == m + i]
            unhandled += fast(exe, p.expand(sub), w + (i,), log)
    return unhandled


def run():
    assert tuple(p.RIVALS) == tuple(combinations(range(4), 2))
    logs = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "pack"
        subprocess.run(
            ["g++", "-march=native", "-O3", "-std=c++17", "-x", "c++", "-", "-o", exe],
            input=PACKER + FAST,
            text=True,
            check=True,
        )
        V, stats = generate(exe)
        exceptions, _ = old.illegal()
        V = V[~np.isin(V & np.uint64((1 << 56) - 1), pack(exceptions))]
        print("failures", len(V), len(exceptions), flush=True)
        for w in (A, B):
            Y = unpack(V) if w == A else p.expand(p.expand(exceptions))
            tree = []
            left = fast(exe, Y, w, tree)
            logs.append({"word": w, "size": len(Y), "post": tree, "open": left})
    return {"stats": stats, "prefix": len(exceptions), "tabs": logs}


if __name__ == "__main__":
    emit(run)
