// First non-improving exchange, then the best second move below the
// old bound. The first list is in exact order of the interim price.
#define main archived_one_step_search
#include "_descent.cpp"
#undef main
#include <set>
#include <tuple>

using Edge = tuple<Score,int,int>;
using Deck = set<Edge>;

static Deck near(const Row &g,const vector<Row> &C,size_t keep,const Score &ceiling) {
    int m=g.size();
    vector<int> order(m);
    iota(order.begin(),order.end(),0);
    sort(order.begin(),order.end(),[&](int i,int j){return abs(g[i])!=abs(g[j])?abs(g[i])>abs(g[j]):i<j;});
    Deck result;
    for(int r=0;r<int(C.size());r++) {
        const Row &c=C[r];
        for(int j=0;j<m;++j) {
            const Score *bound=result.size()==keep?&get<0>(*result.rbegin()):ceiling.first>0?&ceiling:nullptr;
            if(bound && abs(g[j])>bound->first)continue;
            Z u=abs(g[j]),a=u,v;
            for(int l:order) {
                if(l==j)continue;
                v=g[j]*c[l]-g[l]*c[j];
                if(abs(v)>u)u=abs(v);
                if(bound && u>bound->first)break;
                a+=abs(v);
                if(bound && u==bound->first&&a>bound->second)break;
            }
            if(bound && (u>bound->first||(u==bound->first&&a>bound->second)))continue;
            if(ceiling.first>0 && !(Score{u,a}<ceiling))continue;
            if(gcd(g[j],c[j])!=1)continue;
            result.emplace(Score{u,a},r,j);
            if(result.size()>keep) result.erase(prev(result.end()));
        }
    }
    return result;
}

static void install(Row &g,vector<Row>& C,int k,int j) {
    if(g[j]) return replace_one(g,C,k,j);
    const Row c=C[k];
    assert(abs(c[j])==1);
    C[k].assign(g.size(),0); C[k][j]=1;
    for(auto &b:C){
        Z v=b[j]*c[j];
        for(size_t h=0;h<g.size();h++)b[h]-=v*c[h];
        b[j]=v;
    }
}

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m,k,T;
    if(!(cin>>m>>k>>T) || T<1)return 2;
    Row g(m);
    vector<Row>C(k,Row(m));
    for(auto &v:g) if(!(cin>>v))return 3;
    for(auto &b:C)for(auto &v:b) if(!(cin>>v))return 3;
    auto start=cost(g);
    auto choices=near(g,C,T,{0,0});
    cout<<"menu "<<choices.size()<<endl;
    int i=0;
    for(const auto &[fee,r,j]:choices){
        ++i;
        assert(fee>=start);
        auto h=g;
        auto B=C;
        install(h,B,r,j);
        assert(cost(h)==fee);
        auto next=near(h,B,1,start);
        if(next.empty()) continue;
        auto [low,z,y]=*next.begin();
        cout<<"detour "<<i<<" "<<j<<" "<<r<<" "<<y<<" "<<z<<" "<<fee.first<<" "<<fee.second<<" "<<low.first<<" "<<low.second<<endl;
        return 0;
    }
    cout<<"open "<<i<<endl;
}
