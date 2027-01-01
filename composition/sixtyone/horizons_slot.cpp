// Simultaneous one-slot subtraction, preserving both long vectors.
// The five independent changes of basis never touch the four local rows.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <vector>
#include <unordered_map>
using namespace std;
using U = uint32_t;
using V = vector<U>;

struct Sig {
    U left=0,right=0,b=0;
    Sig operator+(const Sig& v) const {return {left|v.left,right|v.right,b^v.b};}
};
struct Three {
    Sig z[3];
    Three operator+(const Three& v) const {return {z[0]+v.z[0],z[1]+v.z[1],z[2]+v.z[2]};}
};
int rk(U x) {
    U h[5]={}; int d=0;
    for (;x;x&=x-1){
        U z=countr_zero(x);
        while(z&&h[countr_zero(z)]) z^=h[countr_zero(z)];
        if(z) {h[countr_zero(z)]=z; ++d;}
    }
    return d;
}
// q-dimensional operation. Eliminate remaining left and right tests by
// building orthogonal subspaces and restricting B to their product.
struct Change {
    U q,id=0;
    unordered_map<uint64_t,int> cache;
    Change(int n) : q(n) {for(U i=0;i<q;i++) id|=1u<<((q+1)*i);}
    int operator()(Sig s){
        auto [l,r,b]=s;
        uint64_t k=l | (uint64_t(r)<<8) | (uint64_t(b)<<16);
        // All 3 observations here use short completions of rank <=3.
        auto itr=cache.find(k);
        if(itr!=cache.end())return itr->second;
        int n=rk(l)+rk(r)-q;
        U h=0;
        for(U j=1;j<1u<<q;j++){
            U y=l;
            while(y && !(popcount(j&U(countr_zero(y)))&1)) y&=y-1;
            if(y) continue;
            U z=0;
            for(U i=0;i<q;i++) if(popcount(((b^id)>>(i*q))&j)&1) z|=1u<<i;
            h|=1u<<z;
        }
        n+=rk(h|r)-rk(r);
        return cache.emplace(k,n).first->second;
    }
};
U tr(U v,V const& rows){
    U a=0;
    while(v){a^=rows[countr_zero(v)];v&=v-1;}
    return a;
}
V transpose(V const& rows,int n){
    V t(n);
    for(int i=0;i<n;++i)for(int j=0;j<(int)rows.size();j++)if(rows[j]>>i&1)t[i]|=1u<<j;
    return t;
}
V ker(V const& rows,int n){
    V a,b(n);
    for(U v=1;v<1u<<n;++v){
        if(tr(v,rows)) continue;
        U z=v;
        while(z&&b[countr_zero(z)])z^=b[countr_zero(z)];
        if(z){b[countr_zero(z)]=z;a.push_back(v);}
    }
    return a;
}
struct Map {
    int k,n,p;
    V L[16],Lt[16],X,Y;
    Map(int key,int dim,int h,V const& labels) : k(key),n(dim),p(h) {
        for(int s=0;s<16;s++){
            L[s]=V(n);
            for (int i=0;i<4;i++)if(s>>i&1)
                for(int j=0;j<n;j++)L[s][j]^=labels[i*n+j];
            Lt[s]=transpose(L[s],n);
        }
    }
    // Complete just the small map. The lower right square is unspecified.
    int setup(int s){
        V a=L[s];
        U free=0;
        for(int i=p;i<n;i++) {
            a[i]&=(1u<<p)-1;
            for(int j=p;j<n;j++)free|=1u<<(i*n+j);
        }
        int best=n+1;
        V row,coords;
        for(U y=free;;y=(y-1)&free){
            row.clear(); coords.clear();
            for(int i=0;i<n;i++){
                U x=a[i]|((y>>(i*n))&((1u<<n)-1));
                U t=0;
                for(;t<1u<<row.size();t++)if(tr(t,row)==x)break;
                if(t==1u<<row.size())row.push_back(x);
                coords.push_back(t);
            }
            if((int)row.size()<best){X=coords;Y=transpose(row,n);best=row.size();}
            if(!y) break;
        }
        assert(best<=3);
        return best;
    }
    // -2 local core, -1 intact exterior block, >=0 a particular centre.
    Sig part(int t,int type,int h,U u,U v) const {
        int m=type==-2?4:type==-1?2:1;
        int a=h==1?n:p, b=h==0?n:p;
        V rows,cols,ui,vi,A;
        vector<int> I,J;
        for(int i=0;i<m;i++){
            V left=ker(type<0?V(n):L[1<<(type^1)],a);
            V right=ker(type<0?V(n):Lt[1<<(type^2)],b);
            for(U x:left){I.push_back(i);rows.push_back(x);ui.push_back((u>>i&1)?tr(x,X):0);}
            for(U x:right){J.push_back(i);cols.push_back(x);vi.push_back((v>>i&1)?tr(x,Y):0);}
        }
        for(int r=0;r<(int)rows.size();r++){
            U z=0;
            for(int c=0;c<(int)cols.size();c++){
                int i=I[r],j=J[c];
                int x=type>=0?type:i/2==j/2?(2*(i&1)+(j&1)):i==2&&j==0?t:-1;
                if(x>=0&&(popcount(tr(rows[r],L[1<<x])&cols[c])&1))
                    z|=1u<<c;
            }
            A.push_back(z);
        }
        U used=0;Sig z;
        for(int i=0;i<(int)A.size();++i) if(A[i]) {
            int j=countr_zero(A[i]);
            used|=1u<<j;
            for(U x=vi[j];x;x&=x-1) z.b^=ui[i]<<(countr_zero(x)*dimen());
            for(int r=i+1;r<(int)A.size();r++)if(A[r]>>j&1){A[r]^=A[i];ui[r]^=ui[i];}
            for(U x=A[i]^(1u<<j);x;x&=x-1)vi[countr_zero(x)]^=vi[j];
        }else z.left|=1u<<ui[i];
        for(int j=0;j<(int)vi.size();j++)if(!(used>>j&1))z.right|=1u<<vi[j];
        z.left&=~1u;z.right&=~1u;
        return z;
    }
    int dimen() const {
        U x=0;for(U y:X)x|=y;return bit_width(x);
    }
    Three abc(int t,int type,U u,U v) const {
        return {part(t,type,0,u,v),part(t,type,1,u,v),part(t,type,2,u,v)};
    }
};
struct Pair { U u,v;int need; };
vector<Pair> ext;
Pair center[]={{0,0,0},{1,0,1},{0,1,1},{1,1,1},{1,2,2}};
struct Test {
    Three loc[256],outer[160],cent[625];
    Change delta;
    int k;
    Test(int t,const Map& p):delta(p.dimen()),k(p.k){
        for(int i=0;i<256;i++)loc[i]=p.abc(t,-2,i%16,i/16);
        for(int i=0;i<(int)ext.size();i++){
            auto [u,v,n]=ext[i];
            for(int j=0;j<n;j++)outer[i]=outer[i]+p.abc(t,-1,u>>(2*j),v>>(2*j));
        }
        for(int j=0;j<4;j++)for(int x=0;x<5;x++){
            auto [u,v,n]=center[x];
            Three w{};
            for(int i=0;i<n;i++)w=w+p.abc(t,j,u>>i,v>>i);
            int m=1;for(int a=0;a<j;a++)m*=5;
            for(int i=0;i<625;i++)if((i/m)%5==x)cent[i]=cent[i]+w;
        }
    }
    bool pass(const Three& x){
        return delta(x.z[0])+delta(x.z[1])-delta(x.z[2])==-int(delta.q);
    }
};
int main(){
    for(U u:{0u,1u,2u,3u,9u}){
        int r=u==0?0:u==9?2:1;
        for(U v=0;v<(1u<<(2*r));v++)for(U w:{0u,1u,2u,3u,9u}){
            ext.push_back({u,v|(w<<(2*r)),r+(w==9?2:w==0?0:1)});
        }
    }
    assert(ext.size()<=160);
    int t,k,n,p;
    vector<Map> maps;
    while(cin>>t>>k>>n>>p){
        if(k==-1)break;
        V v(4*n);for(U& x:v)cin>>x;
        maps.emplace_back(k,n,p,v);
    }
    for(int s=1;s<=15;s++){
        if(t==0&&(s==6||s==9))continue;
        vector<Test> a;
        for(auto& m:maps)if(m.setup(s))a.emplace_back(t,m);
        // Emit each survivor once, with its exact component requirements.
        // Lock the material together, including slots missing one local leg.
        size_t kept=0;
        // A passing larger support is irrelevant to the subsequent span
        // whenever an identical dyad projection already fits a smaller one.
        vector<vector<array<int,5>>> used(65536);
        for(int i=0;i<256;i++)for(int j=0;j<(int)ext.size();j++){
            if(t==0&&popcount(U(s))%2){
                auto [u,v,m]=ext[j];
                if(((u^(u>>1))&85)||((v^(v>>1))&85))continue;
                // Both local legs must be in the images of the tight
                // all-ones substitution. Solve T x = u for one x.
                auto G=[](U x){ return ((popcount(x&3)%2)*3u) ^ ((popcount((x>>2)&3)%2)*12u) ^ ((x&1)<<2); };
                auto H=[](U x){ return ((popcount(x&3)%2)*3u) ^ ((popcount((x>>2)&3)%2)*12u) ^ ((x&4)>>2); };
                U y=0,z=0;
                while(y<16&&G(y)!=U(i%16))++y;
                while(z<16&&H(z)!=U(i/16))++z;
                if(y==16||z==16||!((popcount(y&U(i/16))+popcount(u&v&85))&1))continue;
            }
            auto& first=a[0];
            Three q=first.loc[i]+first.outer[j];
            for(int l=0;l<625;l++){
                if(!first.pass(q+first.cent[l]))continue;
                int r=1;
                while(r<(int)a.size()&&a[r].pass(a[r].loc[i]+a[r].outer[j]+a[r].cent[l]))r++;
                if(r==(int)a.size()){
                    kept++;
                    auto [u,v,m]=ext[j];
                    if(t==0&&popcount(U(s))==3){
                        int which=s==7?0:s==11?1:s==13?2:3;
                        int pos=3;
                        for(int h=0;h<which;h++)pos*=5;
                        assert(i==0||i==12||i==48||i==60);
                        assert(l==pos && u==3 && (v==3||v==15));
                    }
                    int x=0;
                    for (int h=0;h<m;h++) for (int w=0; w<4;w++)
                        x^=((u>>(2*h+w/2))&(v>>(2*h+w%2))&1u)<<w;
                    array<int,5> demand={m};
                    int y=l;
                    for (int w=0;w<4;w++,y/=5) {
                        if(y%5==3)x|=1<<(4+w);
                        demand[1+w]=center[y%5].need;
                    }
                    auto& current=used[256*x+i];
                    bool ok=true;
                    for(auto& d:current) if(d[0]<=demand[0]&&d[1]<=demand[1]&&d[2]<=demand[2]&&d[3]<=demand[3]&&d[4]<=demand[4]){ok=false;break;}
                    if(!ok)continue;
                    current.push_back(demand);
                    cout<<s<<" "<<i<<" "<<u<<" "<<v<<" "<<m<<" "<<l<<"\n";
                }
            }
        }
        if(t==0&&popcount(U(s))==3)assert(kept==8);
        cerr<<s<<" "<<kept<<"\n";
    }
    return 0;
}
