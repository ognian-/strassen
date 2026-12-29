// A failed inverse on the trailing marks excludes every longer completion.
#include <cstdint>
#include <cstdio>
#include <algorithm>
#include <array>
#include <vector>
#include <cassert>
using namespace std;
using Z=uint64_t;
constexpr int K=11;
int D,H;
vector<int> menu[K+1];
long long cap;
int current[K+1],witness[K+1][K+1];
struct Record {long long visited,success,stop;} tally[K+1];

template<int k>struct Extension{
    static constexpr int N=1<<k,B=(N+63)/64;
    using P=array<Z,B>;
    P keep{},low[6]{},mat[N];
    int seen[N]{},tag=0;
    vector<int> supports;
    void init(){
        supports.clear();keep.fill(0);
        for(int i=0;i<N;i++){
            int t=__builtin_popcount(i);
            if(t>D)keep[i/64]|=Z(1)<<(i%64);
            if(t<D)supports.push_back(i);
        }
        for(int j=0;j<6;j++){
            for(int i=0;i<64;i++)if(i>>j&1)low[j][0]|=Z(1)<<i;
        }
    }
    void join(P& a,int j){
        if(j<6){
            int d=1<<j;Z m=low[j][0];
            for(auto& v:a)v=(v^(v<<d))&m;
        }else{
            int h=1<<(j-6);
            for(int i=0;i<B;i+=2*h)for(int r=i;r<i+h;r++){
                a[r+h]^=a[r];a[r]=0;
            }
        }
    }
    bool usable(P a,bool store){
        for(int i=B-1;i>=0;i--){
            a[i]&=keep[i];
            while(a[i]){
                int t=63-__builtin_clzll(a[i])+i*64;
                if(seen[t]!=tag){
                    if(!store)return false;
                    for(int j=0;j<=i;j++)mat[t][j]=a[j]&keep[j];
                    seen[t]=tag;
                    return true;
                }
                for(int j=0;j<=i;j++)a[j]^=mat[t][j];
            }
        }
        return true;
    }
    bool solve(int shift){
        if(k<=D)return true;
        int x[N],y[N];y[0]=shift;
        for(int i=0;i<k;i++)for(int j=0;j<(1<<i);j++)
            y[j+(1<<i)]=y[j]+(current[k-i]<<i);
        for(int i=0;i<N;i++)x[y[i]&(N-1)]=i|(y[i]&N);
        for(int d=1;d<N;d*=2)for(int i=0;i<N;i+=2*d)
            for(int j=i;j<i+d;j++)x[j+d]^=x[j];
        P g{},req[k]{};
        bool costly=false;
        for(int i=0;i<N;i++){
            Z bit=Z(1)<<(i%64);
            if(x[i]&N)g[i/64]|=bit;
            int r=x[i]&(N-1);
            if(r&&(keep[i/64]&bit)){
                costly=true;
                for(;r;r&=r-1)req[__builtin_ctz(r)][i/64]|=bit;
            }
        }
        if(!costly)return true;
        ++tag;
        for(int s:supports){
            P a=g;
            for(int z=s;z;z&=z-1)join(a,__builtin_ctz(z));
            usable(a,true);
        }
        for(int i=k-1;i>=0;i--)if(!usable(req[i],false))return false;
        return true;
    }
};
template<int k> Extension<k> ext;
template<int k> void init(){
    ext<k>.init();
    if constexpr(k<K)init<k+1>();
}
template<int k> void search(){
    if(k>H)return;
    for(int w:menu[k]){
        auto& t=tally[k];
        if(t.visited>=cap){t.stop++;break;}
        ++t.visited;
        current[k]=w;
        // Fix low input 1. Its trailing output is translated by floor(w/2).
        if constexpr(k>1)if(!ext<k-1>.solve(w/2))continue;
        if(!ext<k>.solve(0))continue;
        if(!t.success++)for(int j=0;j<=k;j++)witness[k][j]=current[j];
        if constexpr(k<K)search<k+1>();
    }
}
int main(){
    while(scanf("%d%d%lld",&D,&H,&cap)==3){
        assert(H<=K&&D>0);
        for(int i=1;i<=H;i++){
            int s; if(scanf("%d",&s)!=1)return 2;
            menu[i].resize(s);
            for(int& v:menu[i])if(scanf("%d",&v)!=1)return 3;
            tally[i]={0,0,0};
        }
        init<1>();search<1>();
        for(int k=1;k<=H;k++){
            auto t=tally[k];
            printf("%d %d %lld %lld %lld",D,k,t.visited,t.success,t.stop);
            if(t.success)for(int j=k;j>=1;j--)printf(" %d",witness[k][j]);
            puts("");
        }
        fflush(stdout);
    }
}
