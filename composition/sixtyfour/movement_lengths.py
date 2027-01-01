"""Exact bill cost over all individual binary rank lengths."""

import subprocess
from collections import Counter
from functools import cache
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftyseven.movement import read
from ..sixtyone import movement_tariff as old
from ._write import emit

CPP = r"""
const int INF=1000000000;
Board codes[16][32];
int num[16]={};
map<Board,pair<int,int>> opt;
long long trials=0;
int target(Board H,int k,int b){
    if (!k || k==(int)H.size()) return solo(H,k,b) ? 0:INF;
    if (b<0) return INF;
    auto id=H;id.push_back(k*1024+b);
    if(auto it=opt.find(id);it!=opt.end())return it->second.first;
    if(!solo(H,k,b)) return INF;
    int cost=INF,pick=0;
    if(b<=5){
        int ways[7]={1};
        for(int x:H)for(int t=k;t>0;--t) ways[t]+=ways[t-1]*(x>>4);
        cost=ways[k];pick=-1;
    }
    for(int i=H.size()-1;i>=0&&cost;--i){
        if(i+1<(int)H.size()&&H[i]==H[i+1])continue;
        int x=H[i],p=x>>4,q=x&7;
        auto R=H;R.erase(R.begin()+i);
        for(int m=p;m>0;--m){
            int d=1+bits(m);
            if(d>q||d>b)continue;
            ++trials;
            if(target(R,k-1,b-d)==INF)continue;
            int pos=cost,profile=-1;
            for(int j=0;j<num[m]&&pos;++j){
                auto &word=codes[m][j];
                if(word.back()>=q||word.back()>=b)continue;
                long long z=0;
                for(int r:word){
                    z+=target(R,k-1,b-1-r);
                    if(z>=pos)break;
                }
                if(z<pos){pos=z;profile=j;}
            }
            if(pos>=cost)continue;
            auto Z=R;
            if(m<p){Z.push_back(x-16*m-1);sort(Z.begin(),Z.end());}
            int neg=target(Z,k,b-1);
            if(neg<cost-pos){
                cost=neg+pos;
                pick=profile*256+i*16+m;
            }
            if(!cost)break;
            if(!pos)break;
        }
    }
    if(b>5&&cost){
        int wait=target(H,k,b-1);
        if(wait<cost){cost=wait;pick=-2;}
    }
    assert(cost<INF);
    opt[id]={cost,pick};
    return cost;
}
set<Board> shown;
void show(Board H,int k,int b){
    if(!k || k==(int)H.size())return;
    auto id=H;id.push_back(k*1024+b);
    if(!shown.insert(id).second)return;
    auto [c,p]=opt.at(id);
    printf("%d %d %d %d",k,b,c,p);
    for(int x:H)printf(" %d",x);puts("");
    assert(p!=-2);
    if (p==-1)return;
    int i=p/16%16,m=p%16,x=H[i];
    H.erase(H.begin()+i);
    for(int r:codes[m][p/256]) show(H,k-1,b-1-r);
    if(m<(x>>4)){H.push_back(x-16*m-1);sort(H.begin(),H.end());}
    show(H,k,b-1);
}
int main(){
    int a;
    while(scanf("%d",&a)==1) {
        assert(num[a]<32);
        auto &C=codes[a][num[a]++];
        for(int i=0;i<a;++i){int u;assert(scanf("%d",&u)==1);C.push_back(u);}
    }
    idle=true;
    Board root=start(10);
    int cost=target(root,6,29);
    printf("%d %zu %zu %lld\n",cost,opt.size(),prompt.size(),trials);
    show(root,6,29);
}
"""


@cache
def words(m):
    a = []
    for x in product(range(2), range(3), range(5), range(9)):
        y = m - sum(x)
        if y >= 0 and y + sum(n << (4 - j) for j, n in enumerate(x)) == 16:
            a.append(tuple(j for j, n in enumerate((*x, y)) for _ in range(n)))
    return sorted(a, key=lambda v: (sum(v), v))


def solve(shortest):
    source = Path(old.__file__).with_suffix(".cpp")
    src = "#include <set>\n" + source.read_text().split("int main()")[0] + CPP
    with TemporaryDirectory() as d:
        exe = Path(d) / "sale"
        subprocess.run(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-I",
                source.parent,
                "-x",
                "c++",
                "-",
                "-o",
                exe,
            ],
            input=src,
            text=True,
            check=True,
        )
        book = "".join(
            " ".join(map(str, (m, *w))) + "\n"
            for m in range(1, 16)
            for w in words(m)[: 1 if shortest else None]
        )
        out = subprocess.check_output([exe], text=True, input=book).splitlines()
    tally = list(map(int, out[0].split()))
    actions = {}
    for line in out[1:]:
        k, b, c, x, *h = map(int, line.split())
        actions[tuple(h), k, b] = (x, c)
    return tally, actions


def run():
    tally, actions = solve(False)
    print(tally, flush=True)
    data = read("movement_tariff", 61)["archive"]["physical"]
    ranks = tuple(x[2] for x in data)
    sizes = tuple(x[1] for x in data)
    leaves = set()

    def post(h, k, b, ans):
        return old.good(
            tuple(sorted((x >> 4, (x & 7) if bool(x & 8) == ans else 7) for x in h)),
            k,
            b,
        )

    def cut(h, i, m):
        t = h[:i] + h[i + 1 :]
        n = t if h[i] >> 4 == m else tuple(sorted(t + (h[i] - 16 * m - 1,)))
        return t, n

    @cache
    def audit(h, k, b):
        assert b >= 0 and all(old.bits(x >> 4) <= x & 7 for x in h)
        total = old.records(tuple(x >> 4 for x in h), k)
        if not k or len(h) == k:
            assert not k or b >= sum(old.bits(x >> 4) for x in h)
            return Counter({0: total})
        w, c = actions[h, k, b]
        if w == -1:
            assert (
                b <= 5
                and c == total
                and all(post(h, k, b, a) is not None for a in range(2))
            )
            assert old.good(tuple(sorted((x >> 4, x & 7) for x in h)), k, b) is None
            leaves.add((h, k, b, c))
            return Counter({c: c})
        i, m = divmod(w % 256, 16)
        code = words(m)[w // 256]
        d = 1 + max(code)
        assert 1 <= m <= h[i] >> 4 and d <= h[i] & 7
        r, n = cut(h, i, m)
        result = audit(n, k, b - 1).copy()
        for y in code:
            result.update(audit(r, k - 1, b - 1 - y))
        assert result.total() == total and total - result[0] == c
        return result

    start = tuple(
        sorted(old.arrange(s, i == sizes.index(10)) for i, s in enumerate(sizes))
    )
    counts = audit(start, 6, 29)
    assert counts.total() == 185464547 and counts[0] + tally[0] == counts.total()

    def replay(ten, nine, reverse, ans):
        g = {i: (old.arrange(s, i == ten), ranks[i]) for i, s in enumerate(sizes)}
        rec = []
        k = 6
        sold = False

        def rank(i, m):
            rec.extend([i] * old.bits(m))

        while k:
            b = 29 - len(rec)
            if k == len(g):
                for i, (x, _) in sorted(g.items()):
                    rank(i, x >> 4)
                break
            order = sorted(g, key=lambda i: (g[i][0], -i if reverse else i))
            h = tuple(g[i][0] for i in order)
            if not sold:
                w, _ = actions[h, k, b]
                sold = w == -1
            if sold:

                def key(i):
                    x = g[i][0]
                    return (x >> 4, (x & 7) if (i == ten) == bool(ans) else 7)

                order = sorted(g, key=lambda i: (key(i), -i if reverse else i))
                idx, m = post(h, k, b, ans)
            else:
                idx, m = divmod(w % 256, 16)
            i = order[idx]
            if b == 29:
                assert sizes[i] == 9 and m == 8
                i = nine
            x, r = g.pop(i)
            rec.append(i)
            if 0 <= r < m:
                if sold:
                    rank(i, m)
                else:
                    rec.extend([i] * words(m)[w // 256][r])
                k -= 1
            elif m < x >> 4:
                g[i] = (x - 16 * m - 1, r - m if r >= 0 else -1)
        usage = Counter(rec)
        assert len(rec) <= 29 and all(
            usage[i] <= old.cap(s)
            for i, s in enumerate(sizes)
            if (i == ten) == bool(ans)
        )
        return [
            ten,
            nine,
            reverse,
            ans,
            len(rec),
            sold,
            [usage[i] for i in range(len(sizes))],
        ]

    return {
        "nonminimal": sum(w >= 256 for w, _ in actions.values()),
        "lengths": {m: words(m) for m in range(1, 16)},
        "stats": tally,
        "leaves": sorted(leaves),
        "bills": sorted(counts.items()),
        "tapes": [
            replay(i, j, r, a)
            for i, s in enumerate(sizes)
            if s == 10
            for j, t in enumerate(sizes)
            if t == 9
            for r in range(2)
            for a in range(2)
        ],
        "used": [[k, b, w, c, *h] for (h, k, b), (w, c) in sorted(actions.items())],
    }


if __name__ == "__main__":
    emit(run)
