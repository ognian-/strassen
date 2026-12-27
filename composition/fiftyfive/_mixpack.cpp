// Simultaneous small plan minima. Prices are row-wise excesses over separately
// optimal services. The driver checks the global uint16 bound before calling.
#include <cstdint>
#include <algorithm>
#include <cassert>
#include <vector>
extern "C" void solve(int n,int width,int h,const uint16_t *cost,
    const uint64_t *masks,int *best){
 constexpr int length=128;
 int g=(n+8)/9;
 std::vector<uint16_t> bank(512*g*length);
 assert(width%length==0);
 for(int first=0;first<width;first+=length){
  for(int j=0;j<g;j++){
    int size=1<<std::min(n-j*9,9);
    auto block=bank.data()+j*512*length;
    for(int m=1;m<size;m++){
        int i=__builtin_ctz(m);
        auto p=cost+(9*j+i)*width+first;
        auto q=block+(m&(m-1))*length;
        auto t=block+m*length;
        for(int k=0;k<length;k++) t[k]=p[k]+q[k];
    }
  }
  for(int j=0;j<h;j++){
    const uint64_t m=masks[j];
    auto p=bank.data()+(m&511)*length;
    auto q=p;
    auto r=p;
    auto s=p;
    if(g>1)q=bank.data()+(512+((m>>9)&511))*length;
    if(g>2)r=bank.data()+(1024+((m>>18)&511))*length;
    if(g>3)s=bank.data()+(1536+((m>>27)&511))*length;
    uint16_t value=65535;
    for(int k=0;k<length;k++) value=std::min(value,(uint16_t)(p[k]+(g>1?q[k]:0)+(g>2?r[k]:0)+(g>3?s[k]:0)));
    if(value>=best[2*j])continue;
    int k=0;
    while(value!=p[k]+(g>1?q[k]:0)+(g>2?r[k]:0)+(g>3?s[k]:0))k++;
    best[2*j]=value;best[2*j+1]=first+k;
  }
 }
}
