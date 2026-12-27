// Jointly count all tuples of optimal *local* parity kernels and certify
// adaptive depth. Coordinates arrive as little-endian five-bit blocks.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <set>
#include <unordered_map>
#include <vector>

using U=uint32_t;
using List=std::vector<int>;
using Matrix=std::array<U,32>;
struct Kernel {
    U mask;
    int price;
};
std::vector<Kernel> kernels;

void init() {
    // All subspaces by extending each smaller space by one new coset.
    std::set<U> S{1};
    for(auto h:S)
        for(unsigned v=1;v<32;++v)if(!(h>>v&1)){
            U w=h;
            for(U g=h;g;g&=g-1)
                w|=1U<<(std::countr_zero(g)^v);
            assert(w>h);
            S.insert(w);
        }
    assert(S.size()==374);
    for(auto h:S)
        kernels.push_back({h,5-int(std::countr_zero(unsigned(std::popcount(h))))});
    std::sort(kernels.begin(),kernels.end(),[](auto a,auto b){
        return a.price!=b.price?a.price<b.price:a.mask<b.mask;
    });
}

struct Solution {
    int price=100;
    uint64_t count=0;
    std::array<U,3> witness{};
    void offer(const Solution& z, Kernel h, int slot) {
        int d=z.price+h.price;
        if(d>price)return;
        if(d<price){
            *this=z;
            price=d;
            witness[slot]=h.mask;
        }else count+=z.count;
    }
};

std::unordered_map<U,Solution> last_cache;
Solution last(U forbidden) {
    auto t=last_cache.find(forbidden);
    if(t!=last_cache.end())return t->second;
    assert(!(forbidden&1));
    Solution z;
    for(auto h:kernels){
        if(h.price>z.price)break;
        if(h.mask&forbidden)continue;
        z.offer(Solution{0,1,{}},h,2);
    }
    assert(z.count>0);
    if(last_cache.size()<600000)last_cache.emplace(forbidden,z);
    return z;
}

uint64_t probes=0;
Solution pair_price(const Matrix& A) {
    // A[i] is the set of third components at second component i
    // having survived all preceding kernel choices.
    U forbidden=0;
    for(int j=0;j<32;++j) if(A[j]&1) forbidden|=1U<<j;
    int floor=last(A[0]).price;
    Solution z;
    for(auto h:kernels){
        if(h.price+floor>z.price)break;
        if(h.mask&forbidden)continue;
        U W=0;
        for(U g=h.mask;g;g&=g-1)W|=A[std::countr_zero(g)];
        ++probes;
        z.offer(last(W),h,1);
    }
    assert(z.count>0);
    return z;
}

Solution solve(int m,const List& D) {
    // Pad missing initial label positions with a zero digit block.
    std::array<Matrix,32> A{};
    for(int v:D){
        assert(v>0 && v<1<<(5*m));
        int d=v<<(5*(3-m));
        A[d&31][d>>5&31]|=1U<<(d>>10);
    }
    if(m==1)return last(A[0][0]);
    if(m==2)return pair_price(A[0]);
    assert(m==3);
    Solution z;
    int floor=pair_price(A[0]).price;
    U forbidden=0;
    for(int j=0;j<32;++j)if(A[j][0]&1)forbidden|=1U<<j;
    for(auto h:kernels){
        if(h.price+floor>z.price)break;
        if(h.mask&forbidden)continue;
        Matrix B{};
        for(U g=h.mask;g;g&=g-1){
            auto& L=A[std::countr_zero(g)];
            for(int j=0;j<32;++j)B[j]|=L[j];
        }
        z.offer(pair_price(B),h,0);
    }
    assert(z.count>0);
    return z;
}

struct HashList {
    size_t operator()(const List& k) const {
        size_t z=0;
        for(int x:k)z=(z^unsigned(x+1))*0x9e3779b185ebca87ULL;
        return z;
    }
};

struct Depth {
    int m;
    List tree;
    uint64_t visits=0;
    std::unordered_map<List,int,HashList> failed;
    bool test(const List& F,int d) {
        ++visits;
        int n=int(F.size());
        if(n<=1)return true;
        if(n>(1<<d))return false;
        auto it=failed.find(F);
        if(it!=failed.end() && it->second>=d)return false;
        std::vector<std::pair<int,int>> choices;
        for(int j=0;j<m;++j){
            int h[32]={};
            for(int x:F)++h[(x>>(5*j))&31];
            for(int l=1;l<32;l*=2)
                for(int s=0;s<32;s+=2*l)for(int a=s;a<s+l;++a){
                    int w=h[a+l];h[a+l]=h[a]-w;h[a]+=w;
                }
            for(int a=1;a<32;++a){
                int v=std::abs(h[a]);
                if(v<n && n+v<=(1<<d))
                    choices.emplace_back(v,(j<<5)|a);
            }
        }
        std::sort(choices.begin(),choices.end());
        auto pos=tree.size();
        for(auto [v,t]:choices){
            (void)v;
            tree.push_back(t);
            List s[2];
            for(int x:F)
                s[std::popcount(unsigned(x>>((t>>5)*5))&(t&31))&1].push_back(x);
            if(test(s[0],d-1)&&test(s[1],d-1))return true;
            tree.resize(pos);
        }
        failed[F]=d;
        return false;
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    init();
    int m,n,k;
    while(std::cin>>m>>n>>k) {
        assert(m>=1&&m<=3&&n>=0&&k>0);
        List A(n),D(k);
        for(int& x:A)std::cin>>x;
        for(int& x:D)std::cin>>x;
        probes=0;
        auto z=solve(m,D);
        std::cout << z.price << ' ' << z.count << ' ' << probes;
        for(int i=3-m;i<3;++i)std::cout << ' ' << z.witness[i];
        if(n){
            assert(n>=2);
            Depth t;
            t.m=m;
            int d=std::bit_width(unsigned(n-1));
            while(!t.test(A,d)){
                ++d;
                assert(d<=z.price);
            }
            assert(int(t.tree.size())==n-1);
            std::cout << ' ' << d << ' ' << t.visits;
            for(int a:t.tree)std::cout << ' ' << a;
        }
        std::cout<<'\n';
    }
}
