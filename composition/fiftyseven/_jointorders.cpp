// Public count, four fixed menus. Optimize an initial permutation along
// with all table-dependent decisions to replace the entire installation.
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <utility>
#include <vector>

using namespace std;
namespace {
int readint(){
    int v=0;
    assert(scanf("%d",&v)==1);
    return v;
}
int bits(int m){return bit_width(unsigned(m-1));}
struct Option{
    int early,late,weight,peak;
};
struct Bill{
    int constant=0,slope=0;
    int64_t value(int a,int b)const{return int64_t(b)*constant+int64_t(a)*slope;}
    bool operator==(const Bill&)const=default;
};
using Order=vector<int>;
using Result=pair<Bill,Order>;
int free_mode,m,top,vol;
vector<vector<Option>> endpoints;
int reading(const vector<int>& raw,int mask){
    int w[512],h=0;
    for(int t:raw)if((mask>>(abs(t)-1))&1){
        if(h&&w[h-1]==-t)--h;
        else{assert(h<512);w[h++]=t;}
    }
    int a=0;
    if(free_mode)while(a*2<h&&w[a]==-w[h-1-a])++a;
    return h-2*a;
}
void input(){
    m=readint();free_mode=readint();int count=readint();
    assert(m<=12);
    top=1<<m;vol=0;
    endpoints.assign(top*m,{});
    for(int i=0;i<count;i++){
        int z=readint(),late=readint(),size=readint();
        vector<int> obs(size);
        for(int& v:obs){v=readint();assert(v>0&&v<top);}
        vector<vector<int>> word(z);
        for(auto& row:word){
            row.resize(readint());
            for(int& u:row)u=readint();
        }
        vol+=z;
        for(int s=1;s<top;s++){
            unsigned eligible=0;
            bool valid=true;
            for(int v:obs){
                int y=v&s;
                if(!y){valid=false;break;}
                if(!(y&(y-1)))eligible|=y;
            }
            if(!valid||!eligible)continue;
            int k=popcount(unsigned(s));
            int early=z*(7*k+bits(9*k+1));
            int peak=0;
            for(auto& w:word){
                int f=bits(2*k)*reading(w,s);
                early+=f;
                peak=max(peak,7*k+bits(9*k+1)+f);
            }
            assert(early>=late&&early<1024*z);
            for(unsigned x=eligible;x;x&=x-1)
                endpoints[s*m+countr_zero(x)].push_back({early,late,z,peak});
        }
    }
}

// If a fixed-service peak is imposed, retain exactly the transitions
// of minimum fixed sum under that peak before optimizing the new tariff.
vector<unsigned> allow;
void restrict_peak(int bound){
    constexpr int inf=1000000000;
    vector<int> dp(top,inf);dp[0]=0;
    allow.assign(top,0);
    for(int s=1;s<top;s++)for(unsigned x=s;x;x&=x-1){
        int j=countr_zero(x),p=dp[s^(1<<j)];
        if(p==inf)continue;
        for(auto& t:endpoints[s*m+j]){
            if(t.peak>bound){p=inf;break;}
            p+=t.early;
        }
        if(p==inf||p>dp[s])continue;
        if(p<dp[s]){allow[s]=0;dp[s]=p;}
        allow[s]|=1u<<j;
    }
    assert(dp.back()!=inf);
    printf("%d\n",dp.back());
}
map<pair<int,int>,Order> candidates;
Result solve(int a,int b){
    assert(a>=0&&b>0);
    vector<Bill> dp(top);
    vector<int> prev(top);
    for(int s=1;s<top;s++){
        int j0=-1;
        Bill best;
        for(unsigned x=allow.empty()?unsigned(s):allow[s];x;x&=x-1){
            int j=countr_zero(x);
            Bill f=dp[s^(1<<j)];
            for(const auto& item:endpoints[s*m+j]){
                if(b*(item.early-item.late)<=a*item.weight)f.constant+=item.early;
                else{
                    f.constant+=item.late;
                    f.slope+=item.weight;
                }
            }
            if(j0<0||f.value(a,b)<best.value(a,b)||
               (f.value(a,b)==best.value(a,b)&&f.slope<best.slope)){
                j0=j;best=f;
            }
        }
        prev[s]=j0;dp[s]=best;
    }
    vector<int> word;
    for(int s=top-1;s;s^=1<<prev[s])word.push_back(prev[s]);
    reverse(word.begin(),word.end());
    Bill f=dp.back();
    assert(f.slope<=vol);
    candidates.emplace(pair{-f.slope,f.constant},word);
    return {f,word};
}
void divide(Bill x,Bill y){
    if(x==y)return;
    int a=y.constant-x.constant,b=x.slope-y.slope;
    assert(a>0&&b>0);
    auto h=solve(a,b).first;
    if(h.value(a,b)==x.value(a,b))return;
    assert(x.slope>h.slope&&h.slope>y.slope);
    divide(x,h);divide(h,y);
}
}
int main(){
    int menus=readint();
    while(menus--){
        input();
        int trials=readint();
        while(trials--){
        candidates.clear();
        int bound=readint();
        allow.clear();
        if(bound>=0)restrict_peak(bound);
        Bill start=solve(0,1).first,finish=solve(1024,1).first;
        assert(finish.slope==0);
        divide(start,finish);
        printf("%zu\n",candidates.size());
        for(auto& [b,w]:candidates){
            printf("%d %d",b.second,-b.first);
            for(int j:w)printf(" %d",j);
            puts("");
        }
        }
    }
}
