// Fair and minimax site tests. All rows here act on at most twenty bits.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <cstdio>
#include <unordered_map>
#include <vector>

using Mask = unsigned;
using Family = std::vector<Mask>;
struct Hash {
    size_t operator()(const Family& f) const {
        size_t k = 1;
        for (auto v : f) k = k * 54736181 ^ v;
        return k;
    }
};
struct Bill {
    unsigned mean = 0, depth = 0, roots = 0;
};
std::unordered_map<Family, Bill, Hash> history;

Mask support(const Family& f) {
    Mask s = 0;
    for (Mask t : f) s |= t;
    return s;
}

Family canonical(const Family& f) {
    Mask active = support(f);
    std::array<unsigned long long,20> colors = {};
    for (Mask t : f) {
        auto c = 1ULL << (8*(6-__builtin_popcount(t)));
        for (auto b=t; b; b&=b-1) colors[__builtin_ctz(b)]+=c;
    }
    Family out;
    out.reserve(f.size());
    Mask next=1;
    // Components never interact. Reorder the components by their
    // sorted incidence counts before updating their actual addresses.
    std::vector<Family> pieces;
    while (active) {
        Mask connected=active&-active;
        Mask last=0;
        while (last!=connected) {
            last=connected;
            for (auto x:f) if (x&connected) connected|=x;
        }
        active ^= connected;
        std::array<Mask,20> pos={};
        Mask b=1;
        for (Mask w=connected; w; b<<=1) {
            int best=__builtin_ctz(w);
            for (Mask u=w;u;u&=u-1) {
                int i=__builtin_ctz(u);
                if (colors[i]>colors[best]) best=i;
            }
            pos[best]=b;
            w^=1u<<best;
        }
        Family one;
        for (auto x:f) if (x&connected) {
            Mask y=0;
            for (Mask t=x;t;t&=t-1) y|=pos[__builtin_ctz(t)];
            one.push_back(y);
        }
        std::sort(one.begin(),one.end());
        pieces.push_back(std::move(one));
    }
    std::sort(pieces.begin(),pieces.end());
    for (const auto& piece : pieces) {
        for (auto x:piece) out.push_back(x*next);
        next*=support(piece)+1;
    }
    return out;
}

Bill solve(const Family& f, bool named=false) {
    if (f.empty() || !f.front()) return {};
    Family norm;
    if (!named) {
        norm=canonical(f);
        auto it=history.find(norm);
        if (it!=history.end()) return it->second;
        if (history.size()>=750000) { std::fprintf(stderr,"budget reached\n"); std::exit(2); }
    }
    Bill z={1u<<26,21,0};
    Mask used=support(f);
    for (Mask b=used;b;b&=b-1) {
        Mask i=b&-b;
        Family n,y;
        n.reserve(f.size());
        y.reserve(f.size());
        for (auto t:f) {
            if (t&i) y.push_back(t^i);
            else n.push_back(t);
        }
        auto l=solve(n);
        Bill r;
        if (std::find(y.begin(),y.end(),0)==y.end()) {
            size_t mark=y.size();
            for (auto t:n) {
                size_t j=0;
                while (j<mark && (t&y[j])!=y[j]) ++j;
                if (j==mark) y.push_back(t);
            }
            r=solve(y);
        }
        assert(((l.mean+r.mean)&1)==0);
        auto c=(l.mean+r.mean)/2+(1u<<20);
        z.depth=std::min(z.depth,1+std::max(l.depth,r.depth));
        if (c<z.mean) {z.mean=c; z.roots=i;}
        else if (c==z.mean) z.roots|=i;
    }
    if (!named) history.emplace(std::move(norm),z);
    return z;
}
int main() {
    unsigned n;
    while (std::scanf("%u",&n)==1) {
        Family f(n);
        for (auto& m:f) {
            if (std::scanf("%u",&m)!=1 || __builtin_popcount(m)>6 || m>=(1u<<20)) return 3;
        }
        auto b=solve(f,true);
        std::printf("%u %u %u %zu\n",b.mean,b.depth,b.roots,history.size());
        std::fflush(stdout);
    }
}
