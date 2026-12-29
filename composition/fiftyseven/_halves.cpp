// XOR of bit b+1 on 2^b subset sums with summands divisible by 2^i.
// The individual high bits occur evenly. Count the carries across the cut.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <vector>
#include <algorithm>
using Z=unsigned long long;
int main(){
    int b,n;
    while(scanf("%d %d",&b,&n)==2){
        assert(b>=1&&b<=51&&n>0);
        const int half=(b+1)/2;
        const Z size=1u<<(b+1-half);
        std::vector<Z> low(1,0),high(1,0);
        for(int i=0;i<b;i++){
            Z a; if(scanf("%llu",&a)!=1)return 2;
            assert(!(a&((1ull<<i)-1)));
            auto& L=i<half?low:high;
            auto k=L.size();
            L.resize(2*k);
            for(size_t t=0;t<k;t++)L[t+k]=L[t]+a;
        }
        for(auto& t:high)t>>=half;
        std::vector<unsigned char> H(size+1);
        for(int i=0;i<n;i++){
            Z g=0;if(scanf("%llu",&g)!=1)return 3;
            if(b==1){putchar('0'+((low[1]*g>>2)&1));continue;}
            std::fill(H.begin(),H.end(),0);
            for(Z h:high)H[(h*g)&(size-1)]^=1;
            unsigned z=0;
            for(Z h=size;h-->0;)H[h]=(z^=H[h]);
            unsigned hit=0;
            for(Z u:low)hit^=H[size-((u*g>>half)&(size-1))];
            putchar('0'+hit);
        }
        putchar('\n');
        fflush(stdout);
    }
}
