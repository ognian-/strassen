// Worst entry of a full integral population decoder in two-loss service.
// All changes of basis are unimodular. Floating arithmetic proposes short bases only.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdlib>
#include <iostream>
#include <utility>
#include <vector>

using I = long long;
using Z = __int128;
constexpr int N=78, D=8;
using Row=std::array<I,N>;
using Basis=std::array<Row,D>;
using Decoder=std::array<Row,70>;

I narrow(Z a) { assert(a>-(Z(1)<<57) && a<(Z(1)<<57)); return I(a); }
Z absz(Z a) { return a<0?-a:a; }
I near(Z a,Z b) {
    assert(b);
    I x=narrow((absz(a)+absz(b)/2)/absz(b));
    return (a<0)!=(b<0)?-x:x;
}
void shift(Row &a,const Row&b,I x) {
    if(x) for(int j=0;j<N;++j) a[j]=narrow(a[j]+Z(x)*b[j]);
}
Z dot(const Row &a, const Row&b){
    Z s=0;
    for(int j=0;j<N;++j)s+=Z(a[j])*b[j];
    return s;
}
I peak(const Row& r){
    I a=0;
    for(I x:r)a=std::max(a,std::abs(x));
    return a;
}
void compact(Basis &b,int d,bool rough=false){
    // Strict pairwise descent preserves all rows over the integers.
    if(rough)for(int turn=0;;++turn){
        assert(turn<=300);
        bool changed=false;
        for(int i=1;i<d;++i)for(int h=0;h<i;++h){
            if(dot(b[h],b[h])>dot(b[i],b[i]))std::swap(b[h],b[i]);
            Z a=dot(b[i],b[h]), v=dot(b[h],b[h]);
            if(2*absz(a)>v){shift(b[i],b[h],-near(a,v)); changed=true;}
        }
        if(!changed)break;
    }
    // Lovasz reduction in a proposal metric, checking all integer operations.
    double Q[D][N], v[D], u[D][D];
    int i=0;
    for(int turn=0;i<d;++turn){
        assert(turn<2000);
        for(int j=0;j<N;++j) Q[i][j]=double(b[i][j]);
        for(int h=0;h<i;++h){
            double t=0;
            for(int j=0;j<N;++j)t+=Q[i][j]*Q[h][j];
            u[i][h]=t/v[h];
            for(int j=0;j<N;++j)Q[i][j]-=u[i][h]*Q[h][j];
        }
        double t=0;
        for(double x:Q[i])t+=x*x;
        assert(t>0);
        v[i]=t;
        for(int h=i-1;h>=0;--h){
            I x=std::llround(u[i][h]);
            if(!x)continue;
            shift(b[i],b[h],-x);
            u[i][h]-=x;
            for(int j=0;j<h;++j) u[i][j]-=x*u[h][j];
        }
        if(i && v[i]<(0.96-u[i][i-1]*u[i][i-1])*v[i-1]){
            std::swap(b[i],b[i-1]);--i;
        }else ++i;
    }
}
Row remove(Basis &b,int d,int j){
    // Extract the entire kernel lattice at one coordinate.
    for(;;){
        int p=-1;
        for(int i=0;i<d;++i)if(b[i][j] && (p<0 || std::abs(b[i][j])<std::abs(b[p][j])))p=i;
        assert(p>=0);
        std::swap(b[p],b[d-1]);
        auto& a=b[d-1];
        for(int i=0;i<d-1;++i)shift(b[i],a,-near(b[i][j],a[j]));
        if(std::abs(a[j])==1){
            if(a[j]<0)for(I &x:a)x=-x;
            compact(b,d-1);
            return a;
        }
    }
}

struct Search {
    Basis b;
    int d;
    int piv[D];
    I dual[D][D], det[D], norm[D];

    void prepare(){
        // Fraction-free column elimination. Each dual[k] annihilates rows <k.
        // Entries and intermediate products are checked before narrowing.
        I prev=1;
        Basis a=b;
        I coeff[N][D]{};
        for(int k=0;k<d;++k){
            int p=0;
            for(int t=1;t<N;++t) if(std::abs(a[k][t])>std::abs(a[k][p]))p=t;
            piv[k]=p;
            I z=a[k][p]; assert(z);
            det[k]=z; norm[k]=std::abs(prev);
            for(int h=0;h<k;++h){
                dual[k][h]=coeff[p][h];
                norm[k]+=std::abs(coeff[p][h]);
            }
            dual[k][k]=prev;
            I saved[D]; for(int h=k+1;h<d;++h)saved[h]=a[h][p];
            for(int t=0;t<N;++t){
                I w=a[k][t];
                for(int h=0;h<k;++h)
                    coeff[t][h]=narrow((Z(z)*coeff[t][h]-Z(w)*dual[k][h])/prev);
                coeff[t][k]=-w;
                for(int h=k+1;h<d;++h)
                    a[h][t]=narrow((Z(z)*a[h][t]-Z(w)*saved[h])/prev);
            }
            prev=z;
            for(int h=0;h<=k;++h)assert(eval(k,b[h])==(h==k?z:0));
        }
    }
    Z eval(int k,const Row&r)const{
        Z a=0;
        for(int h=0;h<=k;++h)a+=Z(dual[k][h])*r[piv[h]];
        return a;
    }
    void center(Row& r)const{
        for(int k=d-1;k>=0;--k)shift(r,b[k],-near(eval(k,r),det[k]));
    }
    I best, known;
    Row solution;
    void search(int k,const Row&r){
        // Try every remaining integer capable of strictly improving best.
        const Z w=eval(k,r);
        const I c=-near(w,det[k]);
        for(I s=0;;++s){
            bool any=false;
            for(int sign: {1,-1}){
                if(!s && sign<0)continue;
                I z=c+sign*s;
                if(absz(w+Z(z)*det[k])>Z(best-1)*norm[k])continue;
                any=true;
                if(k==0){
                    I m=0;
                    for(int t=0;t<N;++t){
                        Z x=absz(r[t]+Z(z)*b[0][t]);
                        if(x>=best){m=best;break;}
                        m=std::max(m,I(x));
                    }
                    if(m<best){
                        best=m;
                        solution=r;shift(solution,b[0],z);
                    }
                } else {
                    Row a=r;shift(a,b[k],z);
                    search(k-1,a);
                }
                if(best<=known)return;
            }
            if(!any)return;
        }
    }
    I minimize(Row &r,I threshold){
        center(r); best=peak(r);known=threshold;
        if(best<=known)return best;
        solution=r;
        search(d-1,r);
        r=solution;
        return best;
    }
};
int main(){
    std::ios::sync_with_stdio(false);
    int which;
    while(std::cin>>which){
        Basis old; Decoder section;
        for(auto& row:old) for(auto&x:row)std::cin>>x;
        for(auto& row:section) for(auto&x:row)std::cin>>x;
        int m;
        while(std::cin>>m && m>=0){
            Search all{};all.d=2;
            all.b=old;
            for(int i=0;i<6;++i)if(m>>i&1)all.b[all.d++]=old[2+i];
            compact(all.b,all.d,true); all.prepare();
            Decoder reduced=section;
            for(auto& r:reduced)all.center(r);
            int i;
            while(std::cin>>i && i>=0){
                Search one=all;
                Row p=remove(one.b,one.d--,i);
                one.prepare();
                Decoder base=reduced;
                for(auto& r:base){shift(r,p,-r[i]);one.center(r);}
                for(int part=0;part<2;++part){
                    I height=0;
                    int lost=-1,client=-1;
                    Row witness{};
                    for(int j=part?72:0;j<(part?N:72);++j){
                        if(i==j || (part && !(m>>(j-72)&1)))continue;
                        Search two=one;
                        Row q=remove(two.b,two.d--,j);
                        two.prepare();
                        for(int t=0;t<70;++t){
                            Row r=base[t];
                            shift(r,q,-r[j]);
                            I a=two.minimize(r,height);
                            assert(!r[i]&&!r[j]);
                            if(a>height){height=a;client=t;lost=j;witness=r;}
                        }
                    }
                    assert(lost>=0 && peak(witness)==height);
                    std::cout<<which<<" "<<m<<" "<<i<<" "<<part<<" "<<height<<" "<<lost<<" "<<client;
                    for(I x:witness)std::cout<<" "<<x;
                    std::cout<<'\n';
                }
            }
        }
        std::cout.flush();
    }
}
