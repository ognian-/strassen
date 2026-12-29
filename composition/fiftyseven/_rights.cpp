// Dyadic past intervals and ternary outward rounding for future words.
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <cassert>
#include <algorithm>
#include <array>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;

using Codes=array<int,4>;
using Z=long long;
constexpr int MAX=18,F=10;
inline int lower(Z a,Z b){return int(a/b-(a%b<0));}
inline int upper(Z a,Z b){return -lower(-a,b);}
struct State{
    int h;
    vector<int> t;
    bool operator==(const State& y)const{return h==y.h && t==y.t;}
    void push(int a,int b){
        if(b<=a)return;
        if(!t.empty()&&t.back()>=a)t.back()=max(t.back(),b);
        else{t.push_back(a);t.push_back(b);}
    }
};
struct Hash{
    size_t operator()(const State& s)const{
        size_t k=s.h+43;
        for(auto v:s.t)k=(k^unsigned(v))*1099511628211ULL;
        return k;
    }
    size_t operator()(const Codes& c)const{
        size_t k=67;
        for(auto v:c)k=(k^unsigned(v))*1099511628211ULL;
        return k;
    }
};
int B,den[F+1];
// Intervals for 4x with -B<4x<B. Past denominator 2^MAX remains fixed.
// Future denominator 3^f falls by three, rounding the endpoints outwards.
State step(const State& x,int j,int f){
    int u=f?den[f-1]:1<<MAX;
    State y{j,{}};
    for(int d=-3;d<=3;d++)if((d+3*x.h-2*j)%4==0){
        for(int i=0;i<int(x.t.size());i+=2){
            int r=f?1:3;
            y.push(max(-B*u,lower(x.t[i]*r,2)+4*d*u),
                   min(B*u,upper(x.t[i+1]*r,2)+4*d*u));
        }
    }
    return y;
}
State round_out(const State& x,int f){
    State y{x.h,{}};
    for(int i=0;i<int(x.t.size());i+=2)
        y.push(lower(Z(x.t[i])*den[f],1<<MAX),
               upper(Z(x.t[i+1])*den[f],1<<MAX));
    return y;
}
unordered_map<State,int,Hash> memo[F+1];
unordered_map<Codes,int,Hash> labels[F+1];
int rightname(const State& x,int f){
    if(x.t.empty())return 0;
    if(!f)return 1;
    auto it=memo[f].find(x);
    if(it!=memo[f].end())return it->second;
    Codes u;
    for(int j=0;j<4;j++)u[j]=rightname(step(x,j,f),f-1);
    // Every legal history has some successor for B>=4.
    assert(*max_element(u.begin(),u.end())>0);
    int h=labels[f].emplace(u,1+labels[f].size()).first->second;
    memo[f].emplace(x,h);
    return h;
}

int main(){
    den[0]=1;for(int f=1;f<=F;f++)den[f]=den[f-1]*3;
    int n,m;
    while(scanf("%d%d%d",&B,&n,&m)==3){
        assert((B==4||B==5)&&n<=MAX&&m<=F);
        unordered_map<State,Z,Hash> rows;
        for(int i=0;i<4;i++)rows[{i,{-B*(1<<MAX),B*(1<<MAX)}}]=1;
        for(int z=1;z<=n;z++){
            Z sum=0;int most=0;
            vector<unordered_set<int>> seen(m+1);
            unordered_map<State,Z,Hash> after;
            for(const auto &[x,freq]:rows){
                sum+=freq;
                most=max(most,int(x.t.size()/2));
                if(B==4&&x.t.size()>2){
                    assert(x.t.size()==4&&x.t[1]<=-2*(1<<MAX)&&x.t[2]>=2*(1<<MAX));
                }
                for(int f=1;f<=m;f++)seen[f].insert(rightname(round_out(x,f),f));
                if(z<n)for(int j=0;j<4;j++){
                    State y=step(x,j,0);
                    if(!y.t.empty())after[y]+=freq;
                }
            }
            printf("%d %d %lld %zu %d",B,z,sum,rows.size(),most);
            for(int f=1;f<=m;f++)printf(" %zu",seen[f].size());
            puts("");fflush(stdout);
            rows.swap(after);
        }
        for(int i=1;i<=m;i++){memo[i].clear();labels[i].clear();}
    }
}
