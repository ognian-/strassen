// At most 61 centers. The largest board has 384 unit triangles.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>

using namespace std;
namespace {
using Word=uint64_t;
struct Tiles{array<Word,6> x{};};
int h,n,cap,mx,small;
Tiles demand[61];
Word totals[62],maximal[62],nodes[7],solution[7];
int ranking[61];
vector<Word> through[61];

unsigned cost(const Tiles& p){
    unsigned k=0;
    for(Word v:p.x)k+=popcount(v);
    return k;
}
Tiles unite(Tiles a,const Tiles& b){
    for(int i=0;i<6;i++)a.x[i]|=b.x[i];
    return a;
}
void subsets(const Tiles& current,int j,int k,Word used){
    totals[k]++;
    mx=max(mx,k);
    bool next=false;
    for(int i=j;i<n;i++){
        Tiles a=unite(current,demand[i]);
        if(int(cost(a))>cap)continue;
        subsets(a,i+1,k+1,used|(Word(1)<<i));
        next=true;
    }
    if(next||k<small)return;
    for(int i=0;i<j;i++)
        if(!(used>>i&1)&&int(cost(unite(current,demand[i])))<=cap)return;
    maximal[k]++;
    for(Word t=used;t;t&=t-1)through[countr_zero(t)].push_back(used);
}
bool cover(Word todo,int k){
    nodes[k]++;
    if(!todo)return true;
    int need=popcount(todo)-mx*(k-1);
    if(need>mx)return false;
    if(k==1){
        Tiles a;
        for(Word t=todo;t;t&=t-1)a=unite(a,demand[countr_zero(t)]);
        if(int(cost(a))>cap)return false;
        solution[k]=todo;
        return true;
    }
    int j=0;
    while(!(todo>>ranking[j]&1))++j;
    for(Word mask:through[ranking[j]]){
        if(popcount(mask)<need)break;
        if(popcount(mask&todo)<need)continue;
        if(cover(todo&~mask,k-1)){
            solution[k]=mask;
            return true;
        }
    }
    return false;
}
void solve(int skip,int k){
    fill(begin(solution),end(solution),0);
    fill(begin(nodes),end(nodes),0);
    Word all=(Word(1)<<n)-1;
    if(skip>=0)all^=Word(1)<<skip;
    bool ok=cover(all,k);
    // Every negative result must have searched all relevant maximal sets.
    assert(ok||small<=popcount(all)-(k-1)*mx);
    printf("%d %d %d",skip,k,int(ok));
    for(int i=1;i<=k;i++)printf(" %llu",(unsigned long long)nodes[i]);
    if(ok)for(int i=1;i<=k;i++)printf(" %llu",(unsigned long long)solution[i]);
    puts("");
}
}
int main(){
    assert(scanf("%d%d",&h,&n)==2&&h>=2&&h<=4&&n==1+3*h*(h+1));
    cap=12*h*h;
    for(int i=0;i<n;i++){
        for(auto& x:demand[i].x){
            unsigned long long z=0;
            assert(scanf("%llu",&z)==1);
            x=z;
        }
        assert(2*int(cost(demand[i]))==cap);
    }
    small=h==4?5:1;
    subsets({},0,0,0);
    for(int i=0;i<n;i++){
        ranking[i]=i;
        sort(through[i].begin(),through[i].end(),[](Word a,Word b){
            return popcount(a)==popcount(b)?a<b:popcount(a)>popcount(b);
        });
    }
    sort(ranking,ranking+n,[](int i,int j){
        auto a=through[i].size(),b=through[j].size();
        return a==b?i<j:a<b;
    });
    for(int i=0;i<=mx;i++)printf(" %llu",(unsigned long long)totals[i]);
    puts("");
    for(int i=0;i<=mx;i++)printf(" %llu",(unsigned long long)maximal[i]);
    puts("");
    int least=h==4?6:5;
    solve(-1,least-1);
    solve(-1,least);
    if(h==2)for(int j=0;j<n;j++)solve(j,least-1);
}
