// Cohort-restricted OR questions. A query touches just one cohort.
// Pack the sorted list into nibbles. Inputs have at most 11 positive
// sizes, each at most 15, with at most six exceptions.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <unordered_map>
#include <unordered_set>

using key = std::uint64_t;
struct Decision {
    int answer;
    int index;
    int take;
};
std::unordered_map<key,Decision> memo;
std::unordered_set<key> sent;

int size(key h) { return h ? (67-__builtin_clzll(h))/4 : 0; }
int width(key h) { return h<2 ? 0 : 64-__builtin_clzll(h-1); }
key drop(key h,int i) {
    return (h & ((1ULL<<(4*i))-1)) | ((h>>(4*i+4))<<(4*i));
}
key enter(key h,int v) {
    if (!v) return h;
    int j=0;
    while (((h>>j)&15)>0 && int((h>>j)&15)<v) j+=4;
    return (h & ((1ULL<<j)-1)) | (key(v)<<j) | ((h>>j)<<(j+4));
}
key state(key h,int k,int b) {return h|(key(k)<<44)|(key(b)<<48);}

bool ask(key h,int k,int b) {
    if (b<0) return false;
    if (!k) return true;
    const int n=size(h);
    if (n<k) return false;
    if (n==k) {
        while(h) {
            b-=width(h&15);
            h>>=4;
        }
        return b>=0;
    }
    const key t=state(h,k,b);
    auto got=memo.find(t);
    if (got!=memo.end()) return got->second.answer;
    // The full count obstruction uses only the surviving positions.
    key a[7]={1};
    for (key y=h;y;y>>=4)
        for (int j=k;j>=1;--j) a[j]+=a[j-1]*(y&15);
    if (a[k]>(1ULL<<b)) return false;
    int last=0;
    for (int i=n-1;i>=0;--i) {
        int p=(h>>(4*i))&15;
        if (p==last) continue;
        last=p;
        key rest=drop(h,i);
        for (int d=width(p);d>=0;--d) {
            if (!ask(rest,k-1,b-1-d)) continue;
            int m=(1<<d)>p ? p : (1<<d);
            if (ask(enter(rest,p-m),k,b-1)) {
                memo.emplace(t,Decision{1,i,m});
                return true;
            }
            // Smaller sets can only worsen the negative reply.
            break;
        }
    }
    memo.emplace(t,Decision{0,-1,0});
    return false;
}

void emit(key h,int k,int b) {
    assert(b>=0);
    if (!k || k==size(h)) return;
    key t=state(h,k,b);
    if (!sent.insert(t).second) return;
    Decision d=memo.at(t);
    assert(d.answer);
    std::printf("%llu %d %d %d %d\n",(unsigned long long)h,k,b,d.index,d.take);
    key r=drop(h,d.index);
    emit(r,k-1,b-1-width(d.take));
    emit(enter(r,int((h>>(4*d.index))&15)-d.take),k,b-1);
}

int main() {
    int n,k,b,limit;
    if(std::scanf("%d%d%d%d",&n,&k,&b,&limit)!=4) return 1;
    assert(1<=n && n<=11 && k<=6 && 1<=k && k<=n && limit<63);
    key h=0;
    for(int i=0;i<n;++i) {
        int p=0;
        if(std::scanf("%d",&p)!=1) return 1;
        assert(1<=p && p<16);
        h=enter(h,p);
    }
    assert(size(h)==n);
    while(b<=limit && !ask(h,k,b)) ++b;
    assert(b<=limit);
    std::printf("%d %zu\n",b,memo.size());
    emit(h,k,b);
}
