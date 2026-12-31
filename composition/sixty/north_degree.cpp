// Minimum interpolation degree over all projected cut words at p = 1,...,5.
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <vector>

using Mask = unsigned;
struct Point {
    int x, y, prod;
};

int inverse(int a, int q) {
    if (q==1) return 0;
    int x=1,y=0,m=q;
    while (m) {
        int t=a/m;
        a-=t*m; std::swap(a,m);
        x-=t*y; std::swap(x,y);
    }
    if (a!=1) std::exit(2);
    return (x+q)%q;
}

int degree(std::vector<Point>& A, int q) {
    // All values kept below q <= 3125, products fit signed 32 bits.
    int d=0;
    for (unsigned j=0;j<A.size();++j) {
        int g=q+1;
        unsigned i=j;
        for (unsigned k=j;k<A.size();++k) {
            int z=std::gcd(A[k].prod,q);
            if (z<g) { g=z; i=k; }
            if (z==1) break;
        }
        std::swap(A[j],A[i]);
        const Point& node=A[j];
        if (node.y%g) std::exit(3);
        int z=(node.y/g*inverse(node.prod/g,q/g))%(q/g);
        if (z) d=j;
        for (unsigned k=j+1;k<A.size();++k) {
            auto& target=A[k];
            target.y=(target.y-(z*target.prod)%q+q)%q;
            target.prod=((target.x-node.x)*target.prod%q+q)%q;
        }
    }
    return d;
}

int main() {
    unsigned n,p,t;
    while (std::scanf("%u %u %u",&n,&p,&t)==3) {
        if (n>4 || p>5 || p==0) return 4;
        std::vector<Mask> requests(t);
        for (auto& m : requests)
            if (std::scanf("%u",&m)!=1 || m >= (1u<<(5*n))) return 5;
        int q=1;
        for (unsigned i=0;i<p;++i) q*=5;
        unsigned N=1;
        for (unsigned i=0;i<n;++i) N*=5;
        int best=-1;
        unsigned row=0, mask=0;
        std::vector<Point> A;
        for (unsigned k=0;k<N;++k) {
            std::array<Point,20> points;
            unsigned h=k;
            for (int r=5;r<5+int(n);++r) {
                const int shifts[5]={-3,-1,0,1,3};
                int cut=h%5;
                h/=5;
                for (int i=0;i<5;++i) {
                    int x=1+4*r*r+r*(shifts[i]+8*(i<cut));
                    points[5*(r-5)+i]={x,(i==2 ? r*r*r%q:0),1};
                }
            }
            for (auto m:requests) {
                A.clear();
                for (auto w=m;w;w&=w-1) A.push_back(points[__builtin_ctz(w)]);
                int d=degree(A,q);
                if (d>best) { best=d; row=k; mask=m; }
            }
        }
        std::printf("%d %u %u\n",best,row,mask);
    }
}
