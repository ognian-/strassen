// Pareto maxima on integer arrays of 32 suffix counts.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <numeric>
#include <vector>

using Row = std::array<int64_t,32>;

extern "C" int frontier(int n, int64_t* flat, int32_t* keep) {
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
    int f=0,prev=-1;
    std::vector<Row> top;
    for(int id:order) {
        if(!total[id]) break;
        if(prev>=0 && rows[id]==rows[prev]) continue;
        prev=id;
        const auto& a=rows[id];
        bool good=true;
        for(auto& b:top) {
            unsigned k=0;
            while(k<32 && a[k]<=b[k]) ++k;
            if(k==32) {
                good=false;
                break;
            }
        }
        if(good) {
            top.push_back(a);
            keep[f++]=id;
        }
    }
    return f;
}
