// Integer verification for the spread-frequency design.
// Arrays are interpreted at the powers of two named below.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>

using I = __int128;
using Z = long long;
constexpr int N=30;
constexpr int b=55, r=28, v=53;
constexpr I one=1;

I mag(I t) { return t<0 ? -t : t; }

bool load(Z a[N][N], int n, int m, I bound) {
    for(int i=0;i<n;++i)for(int j=0;j<m;++j){
        if(std::scanf("%lld",&a[i][j])!=1||mag(a[i][j])>bound)return false;
    }
    return true;
}

bool check() {
    Z B[N][N],R[N][N],V[N][N];
    int k;
    if(std::scanf("%d",&k)!=1||k<12||k>28)return false;
    int w=N-k;
    if(!load(B,N,k,one<<(b+5)))return false;
    if(!load(R,k,N,one<<(r+8)))return false;
    if(!load(V,N,w,one<<v))return false;
    I vr=0,rr=0;
    for(int i=0;i<N;++i){
        for(int j=0;j<w;++j)vr+=I(V[i][j])*V[i][j];
        for(int j=0;j<k;++j)rr+=I(R[j][i])*R[j][i];
    }
    if(vr>(I(25)<<(2*v)))return false;
    int h=0;
    while(h<=8 && rr>(one<<(2*r+2*h)))++h;
    if(h>8)return false;
    // R B differs from the identity by < 1/2 in operator norm.
    for(int i=0;i<k;++i)for(int j=0;j<k;++j) {
        I acc=0;
        for(int p=0;p<N;++p)acc+=I(R[i][p])*B[p][j];
        if(i==j)acc-=one<<(b+r);
        if(64*(mag(acc)+N*32*(one<<(r+8)))>(one<<(b+r)))return false;
    }
    // Compress each pair of rows to the two columns with largest determinant.
    int q=0;
    for(int i=0;i<N;++i)for(int j=0;j<i;++j){
        I md=0,ma=0;
        for(int l=0;l<w;++l){
            ma=std::max(ma,std::max(mag(V[i][l]),mag(V[j][l])));
            for(int t=0;t<l;++t)
                md=std::max(md,mag(I(V[i][l])*V[j][t]-I(V[i][t])*V[j][l]));
        }
        if(!md)return false;
        while(md<((ma<<(v+1))+(one<<q)-1)>>q) {
            if(++q>70)return false;
        }
    }
    I err=0;
    for(int i=0;i<w;++i)for(int j=0;j<k;++j){
        I a=0;
        for(int p=0;p<N;++p)a+=I(V[p][i])*B[p][j];
        err=std::max(err,mag(a));
    }
    // ||V^t B|| <= 2^(-h-q-2).
    if(30*(err+N*32*(one<<v))>(one<<(v+b-h-q-2)))return false;
    std::printf("%d %d\n",h,q);
    return true;
}

int main() {
    for(int t=0;t<595;++t) if(!check()) {
        std::fprintf(stderr,"unverified basis %d\n",t);
        return 1;
    }
}
