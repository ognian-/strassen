// Cover all physical two-bit changes of the nine-shot return panel.
// Input consists of 36 positive block sizes and one fixed-cost cut row
// per optional reading in nondecreasing cost order.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdint>

namespace {
constexpr int N=9, E=202, B=408;
int n, cnt[N][N], price[176], cut[176][E], sum[6][E];
long long visited[6], entered[6], children[6];
int need[N][N], x[N], chosen[6];

bool fill(int k, int room) {
    ++children[k];
    int p=-1,q=-1,w=0;
    for(int i=0;i<N;i++)for(int j=i+1;j<N;j++) {
        int defect=need[i][j]-x[i]-x[j];
        if(defect>room)return false;
        if(defect>w){w=defect;p=i;q=j;}
    }
    if(!w)return true;
    for(int t=0;t<=w;t++) {
        x[p]+=t; x[q]+=w-t;
        if(fill(k,room-w))return true;
        x[p]-=t; x[q]-=w-t;
    }
    return false;
}

bool viable(int k) {
    ++visited[k];
    int z=0,total=0;
    for(int i=0;i<N;i++)for(int j=i+1;j<N;j++) {
        int u=k;
        for(int t=0;t<cnt[i][j];t++)u=std::min(u,sum[k][z++]);
        need[i][j]=need[j][i]=1-u;
        total+=1-u;
    }
    assert(z==E);
    if(total>8*(6-k))return false;
    ++entered[k];
    for(int v=1-k;v<=0;v++)for(int i=0;i<N;i++) {
        int cur=0;
        for(int j=0;j<N;j++){
            x[j]=(i==j?v:std::max(v,need[i][j]-v));
            cur+=x[j];
        }
        if(cur<=6-k && fill(k,6-k-cur))return true;
    }
    return false;
}

bool walk(int k,int a,int budget) {
    if(viable(k)) {
        std::printf("witness %d",k);
        for(int i=0;i<k;i++)std::printf(" %d",chosen[i]);
        for(int v:x)std::printf(" %d",v);
        std::puts("");
        return true;
    }
    for(int i=a;i<n && price[i]<=budget;i++){
        assert(k<5);
        for(int j=0;j<E;j++)sum[k+1][j]=sum[k][j]+cut[i][j];
        chosen[k]=i;
        if(walk(k+1,i,budget-price[i]))return true;
    }
    return false;
}
}

int main() {
    if(std::scanf("%d",&n)!=1 || n<1 || n>176)return 1;
    int total=0;
    for(int i=0;i<N;i++)for(int j=i+1;j<N;j++){
        if(std::scanf("%d",&cnt[i][j])!=1||cnt[i][j]<=0)return 1;
        total+=cnt[i][j];
    }
    if(total!=E)return 1;
    for(int i=0;i<n;i++) {
        if(std::scanf("%d",&price[i])!=1||price[i]<72||(i&&price[i]<price[i-1]))return 1;
        for(int j=0;j<E;j++){
            if(std::scanf("%d",&cut[i][j])!=1||(cut[i][j]!=0&&cut[i][j]!=1))return 1;
        }
    }
    if(walk(0,0,B))return 2;
    for(int k=0;k<=5;k++)std::printf("%d %lld %lld %lld\n",k,visited[k],entered[k],children[k]);
}
