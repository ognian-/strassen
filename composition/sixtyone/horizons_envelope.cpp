// Branch costs for every subset of an ordered pair's 16 rank cells.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
constexpr unsigned M=65536;
struct Sample{
    int t[7],cell;
    int64_t w;
    bool ok;
};
using Set=vector<Sample>;
using Bits=uint32_t;
using Cost=int64_t;
struct L{
    int x,y,code=0,other=0,mask=0;
    auto operator<=>(const L&) const = default;
};
using Hull=vector<L>;
using Forest=vector<Hull>;
void prune(Hull& h){
    sort(h.begin(),h.end());
    int n=0;
    for(L x:h){
        if(n&&(h[n-1].x==x.x||h[n-1].y<=x.y))continue;
        while(n>1){
            auto a=h[n-2],b=h[n-1];
            if(Cost(a.y-b.y)*(x.x-b.x)>Cost(b.y-x.y)*(b.x-a.x)) break;
            --n;
        }
        h[n++]=x;
    }
    h.resize(n);
}
struct Cell{
    int w[16]={};
    unsigned bad=0;
    void put(const Sample& r){
        assert(r.w>0 && r.w<=555633);
        w[r.cell]+=r.w;
        if(!r.ok)bad|=1u<<r.cell;
    }
    void add(vector<int>& sums)const{
        unsigned a=(M-1)^bad, keep=0;
        for(int i=0;i<16;i++)if(w[i]&&(a>>i&1))keep|=1<<i;
        if(!keep)return;
        // The intermediate values for subsets without this rank
        // are valid as well, so compute by deleting the lowest bit.
        static int value[M]={};
        for(unsigned v=0;;){
            v=(v-a)&a;
            if(!v)break;
            value[v]=value[v&(v-1)]+w[countr_zero(v)];
            sums[v]+=value[v];
        }
    }
};
struct Bill {
    vector<int> mass,save;
    unsigned bad;
    Bill(const Set& x,const vector<int>& A,bool detail=true):mass(M),save(M){
        Cell all;
        for(auto& r:x)all.put(r);
        bad=all.bad;
        for(unsigned v=1;v<M;v++)mass[v]=mass[v&(v-1)]+all.w[countr_zero(v)];
        for(unsigned v=1;v<M;v++)if(!(v&bad))mass[v]=0;
        if(!detail)return;
        for(int j:A){
            Cell q[4];
            for(auto& r:x)q[r.t[j]].put(r);
            vector<int> a(M);
            for(auto& z:q)z.add(a);
            for(unsigned v=0;v<M;v++)save[v]=max(save[v],a[v]);
        }
    }
};
Set select(const Set& x,int site,int test){
    Set z;
    for(auto& r:x)if(test>>r.t[site]&1)z.push_back(r);
    return z;
}
Set passed(const Set& x,int j){
    Set z;
    for(auto& r:x)if(r.t[j]>=0)z.push_back(r);
    return z;
}
vector<int> later={2,4,5};
vector<int> fourth={0,1,3,6};
void two(Forest& tree,const Set& x,const vector<int>& A,int tag,const vector<int>* early=nullptr){
    Bill root(x,A,false);
    for(unsigned m=0;m<M;m++){
        int base=early?(*early)[m]:0;
        tree[m].push_back({0,base+root.mass[m],tag});
    }
    for(int site:A)for(int test=1;test<8;test++){
        Bill a(select(x,site,test),A),b(select(x,site,15^test),A);
        for(unsigned m=0;m<M;m++){
            if(!root.mass[m])continue;
            int base=early?(*early)[m]:0;
            int total=root.mass[m];
            int y=base+a.mass[m]+b.mass[m];
            int action=tag+site*8+test;
            auto& out=tree[m];
            out.push_back({total,y,action});
            if(a.mass[m]&&a.save[m])out.push_back({total+a.mass[m],y-a.save[m],action});
            if(b.mass[m]&&b.save[m])out.push_back({total+b.mass[m],y-b.save[m],action});
            if(a.mass[m]&&b.mass[m]&&a.save[m]&&b.save[m])
                out.push_back({total+a.mass[m]+b.mass[m],y-a.save[m]-b.save[m],action});
            if(out.size()>=24)prune(out);
        }
    }
    for(auto& f:tree)prune(f);
}
struct Before{
    Bill a;
    vector<int> mass,save;
    Before(const Set& x):a(x,fourth),mass(M),save(M){
        for(int j:later){
            auto A=fourth;
            A.push_back(j);
            Bill f(passed(x,j),A);
            // No previously mixed cell loses every rejected extension.
            assert(a.bad==f.bad);
            if(j==later.front())mass=f.mass;
            else assert(mass==f.mass);
            for(unsigned m=0;m<M;m++)save[m]=max(save[m],f.save[m]);
        }
    }
    int choices(unsigned m,L* v)const{
        int q=0;
        int w=a.mass[m],p=mass[m],c=w+p;
        v[q++]={0,c};
        if(w&&a.save[m]){
            assert(2*a.save[m]<=c);
            v[q++]={w,c-2*a.save[m]};
        }
        if(p&&save[m])v[q++]={p,c-save[m]};
        return q;
    }
};
void four(Forest& tree,const Set& x){
    Bill root(x,fourth,false);
    for(int j:later){
        auto A=fourth;
        A.push_back(j);
        two(tree,passed(x,j),A,(j+1)*100,&root.mass);
    }
    for(int site:fourth)for(int test=1;test<8;test++){
        Before a(select(x,site,test)), b(select(x,site,15^test));
        for(unsigned m=0;m<M;m++){
            int w=root.mass[m];
            if(!w)continue;
            L s[3],t[3];
            int i=a.choices(m,s),j=b.choices(m,t);
            auto& out=tree[m];
            for(int r=0;r<i;r++)for(int l=0;l<j;l++)
                out.push_back({w+s[r].x+t[l].x,s[r].y+t[l].y,site*8+test});
            if(out.size()>=24)prune(out);
        }
    }
    for(auto& f:tree)prune(f);
}
int main(){
    int n;
    cin>>n;
    Set rows;
    for(int i=0;i<n;i++){
        Sample r{};
        r.ok=true;
        for(int& v:r.t){cin>>v;--v;if(v<0)r.ok=false;}
        cin>>r.w;
        rows.push_back(r);
    }
    assert(cin);
    for(auto [i,j]:vector<pair<int,int>>{{0,1},{1,2},{1,3},{0,1}}){
        // Use the repeated pair last, at the different purchase history.
        static int num=0;
        ++num;
        auto A=num==4?fourth:vector<int>{0,1,2,3,4};
        Set data=rows;
        for(int t:A)data=passed(data,t);
        for(auto& v:data)v.cell=4*v.t[i]+v.t[j];
        Forest tree(M);
        if(num==4)four(tree,data);
        else two(tree,data,A,0);
        Hull all;
        for(unsigned m=0;m<M/2;m++){
            for(auto a:tree[m])for(auto b:tree[M-1-m]){
                all.push_back({a.x+b.x,a.y+b.y,a.code,b.code,int(m)});
            }
            if(all.size()>256)prune(all);
        }
        prune(all);
        cout<<all.size()<<"\n";
        for(auto v:all)cout<<v.x<<" "<<v.y<<" "<<v.mask<<" "<<v.code<<" "<<v.other<<"\n";
    }
}
