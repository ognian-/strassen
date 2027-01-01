// Cost allowances at the next edge-3 boundary, including every skew map.
#define main unpriced_slots
#include "horizons_slot.cpp"
#undef main
using Word=unsigned __int128;
using Half=uint64_t;
int lead(Word x){
    return Half(x>>64)?64+bit_width(Half(x>>64))-1:bit_width(Half(x))-1;
}
struct Sheet {
    Word goal,base[111]={};
    int ask,scalar=0,both=0,rank=0;
    int slack[30];
    Word reduce(Word x)const{
        while(x&&base[lead(x)])x^=base[lead(x)];
        return x;
    }
    void add(Word x){
        if((x=reduce(x))){
            base[lead(x)]=x;
            ++rank;
        }
    }
};
struct Board {
    vector<Sheet> lists;
    vector<int> codes;
    Word ok[30][5]={},active[16]={};
    array<int,5> example{};
};
Word trace(int s,int i,int outer,int centers){
    auto [u,v,m]=ext[outer];
    Word x=Word(1)<<(95+s);
    for(int h=0;h<4;h++)for(int k=0;k<4;k++)
        if((i>>h)&(i>>(k+4))&1)x|=Word(s)<<(4*(4*h+k));
    for (int h=0;h<m;h++)for(int j=0;j<4;j++)
        if((u>>(2*h+j/2))&(v>>(2*h+j%2))&1)x^=Word(s)<<(64+4*j);
    for(int j=0;j<4;j++,centers/=5)if(centers%5==3){
        U proj=(1<<j)|(1<<(j^3));
        x|=Word(s&proj)<<(80+4*j);
    }
    return x;
}
struct Allow {
    int k;
    Sig loc[256],outer[160],cent[625];
    unsigned char need[4096]={};
    Allow(int t,Map& m):k(m.k){
        Test a(t,m);
        for(int i=0;i<256;i++)loc[i]=a.loc[i].z[0];
        for(int i=0;i<(int)ext.size();i++)outer[i]=a.outer[i].z[0];
        for(int i=0;i<625;i++)cent[i]=a.cent[i].z[0];
        int q=a.delta.q, mask=1<<(1<<q);
        assert(q<=2);
        for(U l=0;l<(U)mask;l+=2)for(U r=0;r<(U)mask;r+=2)
            for(U b=0;b<(1u<<(q*q));b++)
                need[l|(r<<4)|(b<<8)]=q+a.delta({l,r,b});
    }
    int cost(int i,int j,int z)const{
        Sig a=loc[i]+outer[j]+cent[z];
        return need[a.left|(a.right<<4)|(a.b<<8)];
    }
};
int main(){
    for(U u:{0u,1u,2u,3u,9u}){
        int r=u==0?0:u==9?2:1;
        for(U v=0;v<(1u<<(2*r));v++)for(U w:{0u,1u,2u,3u,9u}){
            int d=r+(w==9?2:w==0?0:1);
            if(d<=3)ext.push_back({u,v|(w<<(2*r)),d});
        }
    }
    int t,k,n,p;
    vector<Map> maps,ranks;
    for(int j=0;j<2;j++)while(cin>>t>>k>>n>>p){
        if(k==-1)break;
        V v(4*n);for(U& x:v)cin>>x;
        (j?ranks:maps).emplace_back(k,n,p,v);
    }
    vector<Board> cases(10);
    for(auto& row:cases){
        int h;cin>>h;assert(h>0&&h<=128);
        for(int i=0;i<h;i++){
            Sheet x{};
            Half lo,hi;
            cin>>lo>>hi>>x.ask;
            x.goal=Word(lo)|(Word(hi)<<64);
            for(int j=1;j<=15;j++)if(x.ask>>j&1)row.active[j]|=Word(1)<<i;
            for(int j=0;j<30;j++){
                cin>>x.slack[j];
                for(int l=0;l<=4;l++)if(x.slack[j]>=l)row.ok[j][l]|=Word(1)<<i;
            }
            row.lists.push_back(x);
        }
        cin>>h;
        for(int i=0;i<h;i++){
            int z;cin>>z;row.codes.push_back(z);
        }
    }
    assert(cin);
    for(int s=1;s<=15;s++){
        vector<Test> a;
        vector<Allow> full;
        for(auto& m:maps)if(m.setup(s))a.emplace_back(t,m);
        for(auto& m:ranks)if(m.setup(s))full.emplace_back(t,m);
        for(int i=0;i<256;i++)for(int j=0;j<(int)ext.size();j++){
            auto& first=a[0];
            Three w=first.loc[i]+first.outer[j];
            for(auto& row:cases)for(int z:row.codes){
                Word live=row.active[s];
                if(!live||!first.pass(w+first.cent[z]))continue;
                int r=1;
                while(r<(int)a.size()&&a[r].pass(a[r].loc[i]+a[r].outer[j]+a[r].cent[z]))++r;
                if(r<(int)a.size())continue;
                for(auto& f:full){
                    if(f.k>=15)break;
                    live&=row.ok[f.k][f.cost(i,j,z)];
                    if(!live)break;
                }
                if(!live)continue;
                for(Word v=live;v;v^=Word(1)<<lead(v))row.lists[lead(v)].scalar|=1<<s;
                for(auto& f:full){
                    if(f.k<15)continue;
                    live&=row.ok[f.k][f.cost(i,j,z)];
                    if(!live)break;
                }
                if(!live)continue;
                if(!row.example[0])row.example={s,i,j,z,lead(live)};
                Word sig=trace(s,i,j,z);
                for(Word v=live;v;v^=Word(1)<<lead(v)){
                    auto& q=row.lists[lead(v)];
                    q.both|=1<<s;
                    q.add(sig);
                }
            }
        }
    }
    for(auto& row:cases){
        auto [s,i,j,z,h]=row.example;
        auto [u,v,m]=ext[j];
        cout<<s<<" "<<i<<" "<<u<<" "<<v<<" "<<m<<" "<<z<<" "<<h<<"\n";
        for(auto& x:row.lists)cout<<(x.ask^x.scalar)<<" "<<(x.ask^x.both)<<" "<<x.rank<<" "<<(x.reduce(x.goal)==0)<<"\n";
    }
}
