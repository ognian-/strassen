// Integer checks of a proposed left inverse, and optionally a complement.
// Each call checks one support or one retained subset. Magnitude caps
// keep all accumulations below 2^123 in signed 128-bit arithmetic.
#include <cstdint>
#include <algorithm>
using Z = std::int64_t;
using I = __int128;
constexpr I one=1;

I mag(I x) { return x<0 ? -x : x; }

// B is row major n x k scaled by 2^55, with entry uncertainty 32 units.
// R is k x n scaled by 2^18. Return an upper norm exponent.
extern "C" int direct(int n,int k,const Z *B,const Z *R) {
    if((n!=29 && n!=31)|| k<12||k>28) return -1;
    I norm=0;
    for(int i=0;i<n*k;++i) {
        if(mag(B[i])>(one<<60)||mag(R[i])>(one<<54))return -1;
        norm+=I(R[i])*R[i];
    }
    int h=0;
    while(norm>(one<<(36+2*h)))if(++h>36)return -1;
    for(int i=0;i<k;++i){
        I rad=0;
        for(int p=0;p<n;++p)rad+=32*mag(R[n*i+p]);
        for(int j=0;j<k;++j){
            I t=(i==j)?-(one<<73):0;
            for(int p=0;p<n;++p)t+=I(R[n*i+p])*B[k*p+j];
            if(mag(t)+rad>(one<<66))return -1;
        }
    }
    return h;
}

// V is 31 x (31-k) scaled by 2^53. Flag positions requiring a direct check.
extern "C" int flag(int k,const Z *B,const Z *R,const Z *V,Z *visit){
    constexpr int n=31;
    const int h=direct(n,k,B,R);
    if(h<0||h>32)return -1;
    int w=n-k;
    I norm=0;
    for(int i=0;i<n*w;++i){
        if(mag(V[i])>(one<<53))return -1;
        norm+=I(V[i])*V[i];
    }
    if(norm>(I(25)<<106))return -1;
    for(int i=0;i<w;++i){
        I rad=0;
        for(int p=0;p<n;++p)rad+=32*mag(V[w*p+i]);
        for(int j=0;j<k;++j){
            I t=0;
            for(int p=0;p<n;++p)t+=I(V[w*p+i])*B[k*p+j];
            if(mag(t)+rad>(one<<68))return -1;
        }
    }
    int a=0;
    for(int i=0;i<n;++i)for(int j=0;j<i;++j){
        I md=0,ma=0;
        for(int r=0;r<w;++r){
            ma=std::max(ma,std::max(mag(V[w*i+r]),mag(V[w*j+r])));
            for(int s=0;s<r;++s)
                md=std::max(md,mag(I(V[w*i+r])*V[w*j+s]-I(V[w*i+s])*V[w*j+r]));
        }
        visit[a++]=(md==0||md<(ma<<(22+h)));
    }
    return h;
}
