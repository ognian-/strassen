// An integral list with one more reading than the dimension. The maximal
// minors are a primitive signed relation. Keep the outside rows in this list.
#include <algorithm>
#include <cassert>
#include <gmpxx.h>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Z=mpz_class;
using Row=vector<Z>;
using Score=pair<Z,Z>;
static Z quotient(const Z &a,const Z &b) {
    Z t;
    assert(mpz_divisible_p(a.get_mpz_t(),b.get_mpz_t()));
    mpz_divexact(t.get_mpz_t(),a.get_mpz_t(),b.get_mpz_t());
    return t;
}
static Score cost(const Row &g) {
    Score x;
    for (auto &z:g) {
        if (abs(z)>x.first) x.first=abs(z);
        x.second+=abs(z);
    }
    return x;
}
static void center(Row &b,const Row &g,int i) {
    Z r;
    mpz_mod(r.get_mpz_t(),b[i].get_mpz_t(),g[i].get_mpz_t());
    if (r*2>abs(g[i])) r-=abs(g[i]);
    Z t=quotient(b[i]-r,g[i]);
    if (t)
        for(size_t h=0;h<g.size();++h)
            b[h]-=t*g[h];
    assert(b[i]==r);
}
static void replace_one(Row &g,vector<Row>& C,int k,int j) {
    int m=g.size();
    Z G=abs(g[j]),inv;
    Row c=C[k],a(m);
    for(int h=0;h<m;++h) a[h]=g[j]*c[h]-c[j]*g[h];
    a[j]=-g[j];
    assert(G>1);
    assert(mpz_invert(inv.get_mpz_t(),c[j].get_mpz_t(),G.get_mpz_t()));
    int t=0;
    for(int h=1;h<m;++h) if(abs(a[h])>abs(a[t]))t=h;
    C[k].assign(m,0); C[k][j]=1;
    for(auto &b:C){
        Z v=b[j]*inv;
        mpz_mod(v.get_mpz_t(),v.get_mpz_t(),G.get_mpz_t());
        if(v*2>G)v-=G;
        Z z=quotient(b[j]-v*c[j],g[j]);
        for(int h=0;h<m;h++){
            b[h]-=v*c[h];
            b[h]-=z*g[h];
        }
        assert(!b[j]);
        b[j]=v;
        center(b,a,t);
    }
    g.swap(a);
}
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m,k,T;
    if(!(cin>>m>>k>>T))return 2;
    Row g(m);
    vector<Row>C(k,Row(m));
    for(auto &v:g) if(!(cin>>v))return 3;
    for(auto &b:C)for(auto &v:b) if(!(cin>>v))return 3;
    vector<int> order(m);
    iota(order.begin(),order.end(),0);
    for(int t=0;t<=T;++t) {
        Score start=cost(g),best=start;
        int add=-1,drop=-1,checked=0;
        sort(order.begin(),order.end(),[&](int i,int j){return abs(g[i])!=abs(g[j])?abs(g[i])>abs(g[j]):i<j;});
        for(int h=0;h<m;++h) if(abs(g[h])==1) {
            cout<<"unit "<<h<<" "<<start.first<<" "<<start.second<<endl;
            return 0;
        }
        if(t==T) {
            cout<<"limit "<<t<<" "<<start.first<<" "<<start.second<<endl;
            return 0;
        }
        for(int r=0;r<k;r++) {
            const Row &c=C[r];
            for(int j=0;j<m;++j) {
                if(!g[j]||abs(g[j])>best.first) continue;
                Z u=abs(g[j]),a=u,v;
                for(int l:order) {
                    if(l==j)continue;
                    v=g[j]*c[l]-g[l]*c[j];
                    if(abs(v)>u)u=abs(v);
                    if(u>best.first)break;
                    a+=abs(v);
                    if(u==best.first&&a>=best.second)break;
                }
                if(u>best.first||(u==best.first&&a>=best.second))continue;
                ++checked;
                if(gcd(g[j],c[j])!=1)continue;
                best={u,a};add=r;drop=j;
            }
        }
        if(add<0) {
            cout<<"local "<<checked<<" "<<start.first<<" "<<start.second<<endl;
            return 0;
        }
        cout<<"step "<<drop<<" "<<add<<" "<<checked<<" "<<mpz_sizeinbase(best.first.get_mpz_t(),2)<<endl;
        replace_one(g,C,add,drop);
        assert(cost(g)==best && best<start);
    }
    return 4;
}
