// Join two four-dimensional faces under all singleton reference changes.
// Inputs list one representative per lower facet and all upper facets.
#include <bit>
#include <cstdint>
#include <cassert>
#include <cstdio>
#include <algorithm>
#include <array>
#include <vector>
using U=uint32_t;
using vec=std::array<int,16>;
struct Face {U mask; vec v,root;};
int a[32],b[32],cost[32],vertical[16];

int step(int x, int i){
    int v=0;
    for(int j=0;j<i;j++)if((x>>j)&1)v^=32|(1<<i)|(1<<j);
    return v;
}

Face read_face(){
    Face f={};assert(std::scanf("%u",&f.mask)==1);
    auto &[w,v,r]=f;
    for(int i=0;i<16;i++)r[i]=i;
    for(int j=0;j<32;j++)if(w>>j&1){
        int x=a[j],y=b[j],d=v[x]^v[y]^cost[j];
        if(r[x]==r[y]){assert(!d);continue;}
        int old=r[y];
        for(int i=0;i<16;i++)if(r[i]==old){
            r[i]=r[x];
            v[i]^=d;
        }
    }
    return f;
}

int main(){
    int k=0;
    for(int x=0;x<16;x++){
        vertical[x]=step(x,4);
        for(int i=0;i<4;i++)if(!((x>>i)&1)){
            a[k]=x;b[k]=x^(1<<i);cost[k++]=step(x,i);
        }
    }
    int n,m;assert(std::scanf("%d%d",&n,&m)==2);
    std::vector<Face> bottom;
    for(int i=0;i<n;i++){
        auto t=read_face();
        assert(std::popcount(t.mask)==17);
        for(int j=0;j<16;j++){
            assert(t.root[j]==t.root[0]);
            t.v[j]^=vertical[j];
        }
        bottom.push_back(t);
    }
    int counts[18][17]={},best[18]={};
    U lower[18]={}, upper[18]={};
    unsigned char seen[16][64]={};
    int used[16];
    for(int i=0;i<m;i++){
        Face t=read_face();
        int E=std::popcount(t.mask);
        for(const auto &s:bottom){
            vec peak={};int z=0;
            for(int j=0;j<16;j++){
                int p=t.root[j],u=used[j]=s.v[j]^t.v[j];
                if(++seen[p][u]>peak[p]){++peak[p];++z;}
            }
            for(int j=0;j<16;j++)seen[t.root[j]][used[j]]=0;
            counts[E][z]++;
            if(z>best[E]){
                best[E]=z;
                lower[E]=s.mask;
                upper[E]=t.mask;
            }
        }
    }
    for(int i=15;i<=17;i++){
        std::printf("%d %d %u %u",i,best[i],lower[i],upper[i]);
        for(int x:counts[i])std::printf(" %d",x);
        std::printf("\n");
    }
}
