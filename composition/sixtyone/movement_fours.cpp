// Based on LX movement_forest.cpp. Keep its exact full-distance merge.
// Complementary masks for the unpaid edges of the last gap path.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <vector>
#include <algorithm>
#include <map>
#include <tuple>
using namespace std;
using B = uint64_t;
using W = __uint128_t;
inline int lo(B p) { return __builtin_ctzll(p); }
inline B bit(int x) { return B(1)<<x; }

struct Trial {
    B gaps=0, paid=0;
    W other=0;
    int x[4];
};
struct Node {
    int a, b;
};
static int dim[34], op[34], a[34], degree[34];
static Node near_[34];
static B palette=0;
static bool used[573];
static W begin_;
static int trail[573], depth=0;
static long long calls=0, end_=0, found=0, exhausted=0, maximum=0, hits[3]={}, guard[2]={};
static vector<int> endpoints, core;

vector<Trial> generate(int k) {
    vector<Trial> r;
    for(int u:endpoints)for(int w:endpoints)if(u<w)for(int f:core)for(int g:core) {
        if(k==3&&g!=core[0])continue;
        if(k==4&&g==f)continue;
        Trial t{};
        t.x[0]=u;t.x[1]=f;t.x[2]=g;t.x[k-1]=w;
        bool ok=true;
        for(int i=0;i<k&&ok;i++) {
            t.gaps|=bit(t.x[i]);
            int z=t.x[i];
            for(int j=i+1;j<k;j++){
                z+=t.x[j];
                if(j==i+1) {
                    if(z>=64||!(bit(z)&palette)||(bit(z)&t.paid)) {ok=false;break;}
                    t.paid|=bit(z);
                } else {
                    if(z<=33 || (z<64 && bit(z)&palette) || (W(1)<<z)&t.other){ok=false;break;}
                    t.other|=W(1)<<z;
                }
            }
        }
        if(ok)r.push_back(t);
    }
    return r;
}

void witness() {
    found++;
    int n=0;
    for(int k=1;k<=33;k++)if(degree[k]==1&&op[k]>k) {
        int p=0,j=k;
        while(j){
            a[n++]=j;
            int t=near_[j].a==p?near_[j].b:near_[j].a;
            p=j;j=t;
        }
    }
    int check=0;
    for(int i=0;i<n;i++) {
        int u=0;
        for(int j=i;j<n;j++) {
            u+=a[j];
            if(u==285)check+=(i==0)+(j==n-1);
            if(u==286)++check;
        }
    }
    guard[check>1]++;
    printf("w %d %d",check,n);
    for(int k=0;k<n;k++)printf(" %d",a[k]);
    printf("\n");
}

inline int segment(int v,int *o) {
    int p=0,s=0,n=0;
    while(v){
        o[n++]=(s+=v);
        int q=near_[v].a==p?near_[v].b:near_[v].a;
        p=v;v=q;
    }
    return n;
}
inline bool paid(int x,int y) {
    if(!near_[x].a&&!near_[y].a)return true;
    if(near_[x].a&&used[x+y+near_[x].a])return false;
    if(near_[y].a&&used[x+y+near_[y].a])return false;
    int X[24],Y[24],u=segment(x,X),v=segment(y,Y);
    for(int i=0;i<u;i++)for(int j=!i;j<v;j++){
        int z=X[i]+Y[j];
        if(used[z])return false;
        used[z]=true;trail[depth++]=z;
        if(z<128)begin_|=W(1)<<z;
    }
    return true;
}

// Validate a four-letter prefix from either physical end. Keep the two
// lists separate until their required labels and payments are compared.
struct Start {B letters,sums; W reservations;};
static long long pref[2],live4,blocked[3],switched,small;
static vector<Start> starts(int e,B inner,B sums,W older) {
    vector<Start> side;
    for(B p=inner&(sums>>e);p;p&=p-1) {
        int x=lo(p);
        for(B q=inner&~bit(x)&(sums>>x);q;q&=q-1) {
            int y=lo(q);
            int a=e+x+y;
            if(older>>a&1)continue;
            B mask=bit(e+x)|bit(x+y);
            for(B r=inner&~(bit(x)|bit(y))&((sums&~mask)>>y);r;r&=r-1) {
                int z=lo(r),b=x+y+z,c=b+e;
                if((older>>b&1)||(older>>c&1))continue;
                side.push_back({bit(x)|bit(y)|bit(z),mask|bit(y+z),
                    (W(1)<<a)|(W(1)<<b)|(W(1)<<c)});
            }
        }
    }
    return side;
}
static bool first(B live,B twice,B sums) {
    int u=lo(live^twice),v=lo(live^twice^bit(u));
    auto left=starts(u,twice,sums,begin_),right=starts(v,twice,sums,begin_);
    pref[0]+=left.size();pref[1]+=right.size();
    if(left.empty())++blocked[0];
    if(right.empty())++blocked[1];
    if(left.empty()||right.empty())return false;
    for(auto &x:left) for(auto &y:right) {
        if(!(x.letters&y.letters)&&!(x.sums&y.sums)&&!(x.reservations&y.reservations))return true;
    }
    ++blocked[2];
    return false;
}

void visit(B live,B refl,B twice,B sums) {
    if(++calls>end_)return;
    if(!sums){assert(!live);witness();return;}
    B options=0;
    int pivot=0,size=99;
    B closed=0,domain[34];
    for(B p=live^twice;p;p&=p-1) {
        int i=lo(p);
        if(degree[op[i]]==1)closed|=bit(i);
    }
    if(__builtin_popcountll(sums)==1)closed=0;
    for(B p=live;p;p&=p-1) {
        int i=lo(p);
        B o=live&(sums>>i)&~(bit(i)|bit(op[i]));
        if(bit(i)&closed)o&=~closed;
        int a=near_[i].a;
        if(a){
            o&=~B(begin_>>(i+a));
            int b=near_[a].a^near_[a].b^i;
            if(b) {
                B bans=B(begin_>>(i+a+b));
                switched+=bool(o&bans);
                o&=~bans;
            }
        }
        int l=__builtin_popcountll(o);
        if(twice &bit(i)) {
            if(l<2){++hits[0];return;}
            if(l<=4) {
                B ok=0;
                for(B q=o;q;q&=q-1) {
                    int y=lo(q);
                    if((o^bit(y))&~B(begin_>>(i+y)))ok|=bit(y);
                }
                o=ok;l=__builtin_popcountll(o);
                if(l<2){++small;return;}
            }
            if(l==2&&size>1){options=o&-o;pivot=i;size=1;}
        } else {
            if(!l){++hits[0];return;}
            if(l<size){options=o;pivot=i;size=l;}
        }
        domain[i]=o;
    }
    for(B p=sums;p;p&=p-1){
        int j=lo(p);
        B o=live&(refl<<(j-33))&(bit((j+1)/2)-1);
        int l=__builtin_popcountll(o);
        if(l<=4) {
            for(B q=o;q;q&=q-1){
                int y=lo(q),x=j-y;
                if(!(domain[y]&bit(x))||!(domain[x]&bit(y)))o^=bit(y);
            }
            l=__builtin_popcountll(o);
        }
        if(!l){++hits[1];return;}
        if(l<size){options=o;pivot=-j;size=l;}
    }
    for(;options&&calls<=end_;options&=options-1) {
        int y=lo(options),x=pivot<0?-pivot-y:pivot;
        int u=op[x],v=op[y];
        if(!(domain[y]&bit(x))||!(domain[x]&bit(y))) continue;
        int d=depth;
        W old=begin_;
        if(paid(x,y)) {
            int &m=near_[x].a?near_[x].b:near_[x].a;
            int &n=near_[y].a?near_[y].b:near_[y].a;
            m=y;n=x;
            op[u]=v;op[v]=u;
            B next=live,back=refl;
            if(!(twice&bit(x))){next^=bit(x);back^=bit(33-x);}
            if(!(twice&bit(y))){next^=bit(y);back^=bit(33-y);}
            visit(next,back,twice&~(bit(x)|bit(y)),sums^bit(x+y));
            op[u]=x;op[v]=y;
            m=0;n=0;
        } else ++hits[2];
        while(depth>d)used[trail[--depth]]=false;
        begin_=old;
    }
}

int main() {
    int index,m,n;
    long long budget;
    while(scanf("%d%d%d%lld",&index,&m,&n,&budget)==4) {
        palette=0;
        endpoints.clear();core.clear();
        for(int j=1;j<=33;j++){
            assert(scanf("%d",dim+j)==1);
            if(dim[j]==1)endpoints.push_back(j);
            if(dim[j]==2)core.push_back(j);
        }
        for(int j=0;j<22;j++){int z;assert(scanf("%d",&z)==1);palette|=bit(z);}
        auto left=generate(m),right=generate(n);
        calls=found=maximum=exhausted=0;
        blocked[0]=blocked[1]=blocked[2]=pref[0]=pref[1]=live4=switched=small=0;
        hits[0]=hits[1]=hits[2]=guard[0]=guard[1]=0;
        int count=0;
        map<tuple<B,B>,int> groups;
        int before=0;
        for(size_t i=0;i<left.size();i++)for(size_t j=0;j<right.size();j++) {
            auto &t=left[i],&r=right[j];
            if((n==m&&j<=i)||(t.gaps&r.gaps)||(t.paid&r.paid)||(t.other&r.other))continue;
            count++;
            B sums=palette&~(t.paid|r.paid),taken=t.gaps|r.gaps;
            auto id=make_tuple(taken,sums);
            groups[id]++;

            B live=0,refl=0,twice=0;
            begin_=palette|t.other|r.other;
            for(int z=34;z<128;z++)used[z]=(begin_>>z)&1;
            for(int z=1;z<=33;z++) {
                degree[z]=(taken&bit(z))?0:dim[z];
                op[z]=z;
                if(degree[z]){
                    live|=bit(z);refl|=bit(33-z);
                    if(degree[z]==2)twice|=bit(z);
                }
            }
            if(!first(live,twice,sums)){++exhausted;continue;}
            ++live4;
            if(calls>=budget)continue;
            auto entry=calls;
            end_=budget;
            visit(live,refl,twice,sums);
            if(calls<=budget)exhausted++;
            maximum=max(maximum,calls-entry);
            if(found>before) {
                printf("s");
                for(int h=0;h<m;h++)printf(" %d",t.x[h]);
                for(int h=0;h<n;h++)printf(" %d",r.x[h]);
                printf("\n");
                before=found;
            }
        }
        printf("%d %d %d %d %zu %lld %lld %lld %lld %lld %lld %lld %lld %lld\n",
            index,m,n,count,groups.size(),exhausted,calls,maximum,found,hits[0],hits[1],hits[2],guard[0],guard[1]);
        printf("p %lld %lld %lld %lld %lld %lld %lld %lld\n",pref[0],pref[1],blocked[0],blocked[1],blocked[2],live4,switched,small);
        fflush(stdout);
    }
}
