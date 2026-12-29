// Check the parity of the first carry with one omitted switch.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <vector>
#include <algorithm>
using namespace std;
#ifdef WIDER
using Z=unsigned long long;
constexpr char input[]="%llu";
#else
using Z=uint32_t;
constexpr char input[]="%u";
#endif
int main(){
    int b,n;
    while(scanf("%d %d",&b,&n)==2){
        assert(b>0&&b<=int(8*sizeof(Z))-2&&n>0);
        vector<Z> low(1,0),high(1,0),scale(n),score(n);
        for(int i=0;i<b;i++){
            Z a; if(scanf(input,&a)!=1)return 2;
            auto& L=i<12?low:high;
            auto k=L.size();
            L.resize(2*k);
            for(size_t t=0;t<k;t++)L[t+k]=L[t]+a;
        }
        for(auto& a:scale)if(scanf(input,&a)!=1)return 3;
        for(auto h:high){
            for(int i=0;i<n;i++){
                Z r=0, g=scale[i];
                for(auto u:low)r^=(u+h)*g;
                score[i]^=r;
            }
        }
        for(auto s:score)putchar(int('0'+((s>>(b+1))&1)));
        putchar('\n');
        fflush(stdout);
    }
}
