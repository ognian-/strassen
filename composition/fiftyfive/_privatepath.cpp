#include <unordered_map>
// Price all ordered prefixes of private families. With full six-letter
// support enumeration the shorter prefix tariff is computed separately.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>
using namespace std;
using id = uint16_t;
using word = array<id,6>;
vector<id> T,price;
id n,m,all;
struct Paths {
    vector<id> valid[7];
    word a{};
    vector<word> six;
    unsigned long long counts[7]{};
    int best[7]{};
    void visit(int d, int u, word left, const vector<id>& pool, size_t start) {
        counts[d]++;
        if (d==6) { six.push_back(a); return; }
        auto& next=valid[d];
        next.clear();
        for(size_t j=start;j<pool.size();j++) {
            int x=pool[j];
            int y=T[m*u+x];
            if (y==u) continue;
            bool ok=true;
            for(int k=0;k<d;k++) if(T[m*left[k]+x]==y) {ok=false;break;}
            if (ok) next.push_back(x);
        }
        for(size_t j=0;j<next.size();j++) {
            int x=next[j];
            a[d]=x;
            if(all) {
                word p=a;
                do {
                    int value=0;
                    for(int i=0;i<=d;i++) value+=price[i*m+p[i]];
                    best[d+1]=min(best[d+1],value);
                } while(next_permutation(p.begin(),p.begin()+d+1));
            }
            word residual{};
            for(int i=0;i<d;i++) residual[i]=T[m*left[i]+x];
            residual[d]=u;
            visit(d+1,T[m*u+x],residual,next,j+1);
        }
    }
};
struct Floor {
    int length,best;
    unsigned long long examined{};
    vector<id> bound,color;
    vector<id> valid[7];
    unordered_map<unsigned,word> memo;
    word a{},winner{};
    // Exact minimum partial assignment avoiding each single slot.
    word minima(int d,unsigned code) {
        auto it=memo.find(code);
        if(it!=memo.end()) return it->second;
        word result;
        result.fill(100);
        word pos{0,1,2,3,4,5};
        do {
            int value=0;
            for(int i=0;i<d;i++)value+=price[pos[i]*m+a[i]];
            int slot=pos[d];
            if(value<result[slot]) result[slot]=value;
        } while(next_permutation(pos.begin(),pos.begin()+length));
        memo.emplace(code,result);
        return result;
    }
    void visit(int d, int u, word left, const vector<id>& pool, size_t start,unsigned code) {
        auto& next=valid[d];
        next.clear();
        auto cost=minima(d,code);
        int prev=-1, add=100;
        for(size_t j=start;j<pool.size();j++) {
            int x=pool[j];
            if(prev!=color[x]) {
                prev=color[x];
                add=100;
                for(int s=0;s<length;s++)add=min(add,cost[s]+price[m*s+x]);
            }
            if (add>=best)continue;
            examined++;
            int y=T[m*u+x];
            if (y==u) continue;
            bool ok=true;
            for(int k=0;k<d;k++) if(T[m*left[k]+x]==y) {ok=false;break;}
            if (!ok) continue;
            if(d+1==length) {
                best=add;
                a[d]=x;
                word pos{0,1,2,3,4,5};
                do {
                    int value=0;
                    for(int i=0;i<length;i++)value+=price[i*m+a[pos[i]]];
                    if(value==best){
                        for(int i=0;i<length;i++) winner[i]=a[pos[i]];
                        break;
                    }
                } while(next_permutation(pos.begin(),pos.begin()+length));
            } else next.push_back(x);
        }
        for(size_t j=0;j<next.size();j++) {
            int x=next[j];
            int value=100;
            for(int s=0;s<length;s++)value=min(value,cost[s]+price[m*s+x]);
            if (value+(length-d-1)*bound[x]>=best) continue;
            a[d]=x;
            word residual{};
            for(int i=0;i<d;i++) residual[i]=T[m*left[i]+x];
            residual[d]=u;
            visit(d+1,T[m*u+x],residual,next,j+1,code*64+color[x]);
        }
    }
    void run(vector<id> pool,int k,int upper){
        length=k;
        best=upper;
        vector<word> colors;
        for(int i=0;i<m;i++) {
            word c{};
            int v=100;
            for(int j=0;j<k;j++){c[j]=price[j*m+i];v=min(v,(int)c[j]);}
            bound.push_back(v);
            int h=find(colors.begin(),colors.end(),c)-colors.begin();
            if(h==int(colors.size()))colors.push_back(c);
            color.push_back(h+1);
        }
        assert(colors.size()<64);
        stable_sort(pool.begin(),pool.end(),[&](id x,id y){
            return bound[x]!=bound[y]?bound[x]<bound[y]:color[x]<color[y];
        });
        visit(0,0,{},pool,0,0);
        printf("%llu %d",examined,best);
        if(best<upper)for(int j=0;j<k;j++)printf(" %d",winner[j]);
        puts("");
    }
};
int main(){
    assert(fread(&n,2,1,stdin)==1&&fread(&m,2,1,stdin)==1&&fread(&all,2,1,stdin)==1);
    T.resize(m*n);
    price.resize(6*m);
    assert(fread(T.data(),2,T.size(),stdin)==T.size());
    assert(fread(price.data(),2,price.size(),stdin)==price.size());
    vector<id> pool(m);
    for(int i=0;i<m;i++)pool[i]=i;
    if(all==2){
        Floor().run(pool,3,1);
        Floor().run(pool,4,3);
        Floor().run(pool,5,9);
        return 0;
    }
    Paths s;
    fill(s.best,s.best+7,100);
    s.visit(0,0,{},pool,0);
    for(int i=1;i<=6;i++)printf("%llu %d\n",s.counts[i],s.best[i]);
    for(auto &p:s.six) {
        for(auto x:p) printf("%d ",x);
        puts("");
    }
}
