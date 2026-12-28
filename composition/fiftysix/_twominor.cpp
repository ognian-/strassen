// Simultaneous row exchanges. The input is |det A| V A^{-1} modulo 2^60.
#include <cstdint>
#include <cstdio>
#include <vector>
#ifdef __AVX2__
#include <immintrin.h>
#endif

using u64=uint64_t;
constexpr u64 mask=(1ULL<<60)-1;
int main() {
    int n,m;
    u64 d;
    if (fread(&n,4,1,stdin)!=1 || fread(&m,4,1,stdin)!=1 ||
        fread(&d,8,1,stdin)!=1 || !(d&1) || m<2 || n<2) return 2;
    std::vector<u64> a(n*m);
    if(fread(a.data(),8,n*m,stdin)!=a.size()) return 3;
    // 2-adic inverse of d. Each iteration doubles correct digits.
    u64 z=1,count=0;
    for(int k=0;k<6;k++) z*=2-z*d;
    if(z*d!=1) return 4;
    int stride=(m+127)&~127;
    std::vector<uint16_t> low(n*stride),high(n*stride);
    for(int i=0;i<n;++i)for(int j=0;j<m;++j) {
        low[i*stride+j]=a[i*m+j]*z;
        high[i*stride+j]=a[i*m+j];
    }
    for(int i=0;i<n;++i)for(int j=i+1;j<n;++j) {
        auto u=low.data()+i*stride,v=high.data()+j*stride;
        for(int k=1;k<m;++k) {
            if(!((u[k]|v[k])&1))continue;
            auto check=[&](int c) {
                if(c>=k)return;
                count++;
                u64 t=(a[i*m+k]*a[j*m+c]-a[i*m+c]*a[j*m+k])*z;
                if(!((t-1)&mask)||!((t+1)&mask))
                    printf("%d %d %d %d\n",i,j,c,k);
            };
#ifdef __AVX2__
            __m256i U=_mm256_set1_epi16(u[k]),V=_mm256_set1_epi16(v[k]);
            for(int l=0;l<k;l+=128){
                __m256i hit[8];
                for(int q=0;q<8;q++){
                    auto X=_mm256_loadu_si256((__m256i*)(u+l+16*q));
                    auto Y=_mm256_loadu_si256((__m256i*)(v+l+16*q));
                    auto diff=_mm256_sub_epi16(_mm256_mullo_epi16(X,V),_mm256_mullo_epi16(Y,U));
                    hit[q]=_mm256_cmpeq_epi16(_mm256_abs_epi16(diff),_mm256_set1_epi16(1));
                }
                auto A=_mm256_or_si256(_mm256_or_si256(hit[0],hit[1]),_mm256_or_si256(hit[2],hit[3]));
                auto B=_mm256_or_si256(_mm256_or_si256(hit[4],hit[5]),_mm256_or_si256(hit[6],hit[7]));
                if(__builtin_expect(_mm256_movemask_epi8(_mm256_or_si256(A,B)),0)){
                    for(int q=0;q<8;q++)for(unsigned bits=_mm256_movemask_epi8(hit[q])&0x55555555;bits;bits&=bits-1){
                        check(l+16*q+__builtin_ctz(bits)/2);
                    }
                }
            }
#else
            for(int c=0;c<k;c++) {
                uint16_t t=unsigned(u[k])*v[c]-unsigned(u[c])*v[k];
                if(t==1 || t==65535)check(c);
            }
#endif
        }
    }
    printf("%llu\n",(unsigned long long)count);
}
