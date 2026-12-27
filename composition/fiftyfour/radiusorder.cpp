// Pareto order on 32 nonnegative integer coordinates. The bitmap index
// only gives necessary tests. Every positive comparison is checked exactly.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <numeric>
#include <vector>

using Row = std::array<int64_t,32>;
using Word = uint64_t;
constexpr int B=48;

inline bool dominates(const Row& a, const Row& x) {
    for (int j=0;j<32;++j)
        if(a[j]<x[j]) return false;
    return true;
}

struct Index {
    int blocks;
    std::array<std::array<std::vector<Word>,B>,32> maps;
    std::array<std::array<int,B>,32> count{};
    Row top{};
    const std::vector<Row>& points;

    int bin(int j, int64_t x) const {
        return x ? int(1 + x*(B-2)/top[j]) : 0;
    }
    Index(const std::vector<Row>& h): blocks((int(h.size())+63)/64),points(h) {
        for(auto& a:points)
            for(int j=0;j<32;++j)
                top[j]=std::max(top[j],a[j]);
        for(int j=0;j<32;++j) {
            for(auto& v:maps[j]) v.resize(blocks);
            int i=0;
            for(auto& a:points) {
                int t=bin(j,a[j]);
                maps[j][t][i/64]|=Word(1)<<(i%64);
                ++count[j][t];
                ++i;
            }
            for(int t=B-2;t>=0;--t) {
                count[j][t]+=count[j][t+1];
                for(int l=0;l<blocks;++l)
                    maps[j][t][l]|=maps[j][t+1][l];
            }
        }
    }

    bool covered(const Row& x,int limit) const {
        std::array<std::pair<int,const Word*>,32> u;
        for(int j=0;j<32;++j) {
            if(x[j]>top[j]) return false;
            int k=bin(j,x[j]);
            u[j]={count[j][k],maps[j][k].data()};
        }
        // Ties affect the filtering order only.
        std::partial_sort(u.begin(),u.begin()+8,u.end(),
                          [](auto a,auto b){return a.first<b.first;});
        for(int l=0;64*l<limit;++l) {
            Word mask=u[0].second[l]&u[1].second[l]&u[2].second[l];
            if(!mask)continue;
            for(int k=3;k<8;++k) mask&=u[k].second[l];
            while(mask) {
                int i=64*l+std::countr_zero(mask);
                if(i>=limit) return false;
                if(dominates(points[i],x)) return true;
                mask&=mask-1;
            }
        }
        return false;
    }
};

extern "C" int frontier(int n, int64_t* flat, int32_t* keep) {
    if(!n) return 0;
    std::vector<int> order(n);
    std::vector<int64_t> total(n);
    std::vector<Row> rows(n);
    for(int i=0;i<n;++i) {
        std::copy_n(flat+32*i,32,rows[i].data());
        total[i]=std::accumulate(rows[i].begin(),rows[i].end(),int64_t(0));
    }
    std::iota(order.begin(),order.end(),0);
    std::sort(order.begin(),order.end(),[&](int i,int j){
        if(total[i]!=total[j])return total[i]>total[j];
        if(rows[i]!=rows[j])return rows[i]>rows[j];
        return i<j;
    });
    std::vector<int> ids;
    std::vector<Row> H;
    int prev=-1;
    for(int i:order) {
        if(!total[i]) break;
        if(prev>=0 && rows[i]==rows[prev]) continue;
        prev=i;
        bool good=true;
        for(int j=0;j<std::min(64,int(H.size()));++j)
            if(dominates(H[j],rows[i])) {good=false;break;}
        if(good) {
            H.push_back(rows[i]);
            ids.push_back(i);
        }
    }
    Index T(H);
    int f=0;
    for(int j=0;j<int(H.size());++j)
        if(j<64 || !T.covered(H[j],j)) keep[f++]=ids[j];
    return f;
}

// Return the first uncovered index in the *unfiltered* target list.
// Use the same necessary comparison in an independent fixed point check.
extern "C" int uncovered(int m,int64_t* source,int n,int64_t* target) {
    std::vector<Row> H(m);
    for(int i=0;i<m;++i)
        std::copy_n(source+32*i,32,H[i].data());
    Index T(H);
    for(int i=0;i<n;++i) {
        Row x;
        std::copy_n(target+32*i,32,x.data());
        if(!T.covered(x,m)) return i;
    }
    return -1;
}
