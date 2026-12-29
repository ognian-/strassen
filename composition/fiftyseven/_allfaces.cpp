// Complete count classes, also shared by the larger orbit census.
// Group keys are provisional. Resolve every tie using the full sorted edge multiset.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <string>
#include <vector>

using namespace std;
namespace {
using U32=uint32_t;
using U64=uint64_t;
using Edge=uint16_t;
#ifdef EXTENDED_FACE_WALKS
constexpr int E=490,V=172,F=295,MAXLEN=21;
#else
constexpr int E=350,V=128,F=217,MAXLEN=18;
#endif
using Route=array<Edge,MAXLEN>;
int n,length,links,cells,inner;
int edge[V][3],dest[E],leftside[E],rightside[E];
bool active[E],eligible[F];
U32 salt[E];
vector<int> cuts[E];
vector<U64> tokens;
FILE *raw=nullptr;
struct Walk {
    Route word={},sorted={};
    U32 code=0;
};
struct Figures {
    U64 groups=0,ambiguous=0,walks=0,classes=0;
    U64 mandatory=0,nontrivial=0,flats=0,largest=0,largestFaces=0,visits=0;
    U64 costs[MAXLEN+1]={},width[MAXLEN+1]={},sizes[F]={};
} stats[2];
int readnumber() {
    int t; int ok=scanf("%d",&t);
    assert(ok==1);
    return t;
}
void setup(){
    n=readnumber();length=3*n;links=readnumber();
    assert(n>=3&&length<=MAXLEN&&links<E);
    cells=6*n*n;
    inner=6*(n-1)*(n-1);
    for(int t=1;t<=cells;t++)eligible[t]=readnumber();
    for(auto &line:edge)for(int &x:line)x=-1;
    U32 h=7;
    for(int j=0;j<links;++j){
        int v=readnumber(),d=readnumber();
        dest[j]=readnumber();
        assert(v<V && d<3 && dest[j]<V && edge[v][d]<0);
        edge[v][d]=j;
        leftside[j]=readnumber();
        rightside[j]=readnumber();
        assert(leftside[j]<=cells && rightside[j]<=cells);
        int k=readnumber();while(k--)cuts[j].push_back(readnumber());
        h^=h<<13; h^=h>>17; h^=h<<5;
        salt[j]=h;
    }
}
void walks(int v,int *remaining,int depth,U32 code,U32 key){
    if(depth==length){
        assert(v==0);
        tokens.push_back((U64(key)<<32)|code);
        return;
    }
    for(int d=0;d<3;d++)if(remaining[d]){
        --remaining[d];int e=edge[v][d];assert(e>=0);
        walks(dest[e],remaining,depth+1,3*code+d,key+salt[e]);++remaining[d];
    }
}
Walk restore(U32 code){
    Walk t;t.code=code;
    int a[MAXLEN];
    if(n==7){
        // The last 20 trits fit in a word. The missing letter is forced.
        int left=3*n;
        for(int j=length-1;j>0;j--){a[j]=code%3;code/=3;left-=a[j];}
        assert(left>=0&&left<=2);a[0]=left;
    }else{
        for(int j=length-1;j>=0;j--){a[j]=code%3;code/=3;}
    }
    assert(!code);
    int v=0;
    for(int j=0;j<length;j++){
        int e=edge[v][a[j]];
        assert(e>=0);
        v=dest[e];t.word[j]=e;
        int u=j;
        while(u && t.sorted[u-1]>e){
            t.sorted[u]=t.sorted[u-1];
            u--;
        }
        t.sorted[u]=e;
    }
    assert(v==0);
    return t;
}
int parent0[F];
int root(int x){
    int y=x;
    while(parent0[y]!=y)y=parent0[y];
    while(parent0[x]!=x){
        int nxt=parent0[x];parent0[x]=y;x=nxt;
    }
    return y;
}
struct Partition{
    vector<vector<int>> faces;
    int mark[F]={};
    explicit Partition(const Route& row){
        for(int j=0;j<length;++j)active[row[j]]=true;
        iota(parent0,parent0+cells+1,0);
        for(int e=0;e<links;e++)if(!active[e]){
            int x=root(leftside[e]),y=root(rightside[e]);
            if(x!=y)parent0[max(x,y)]=min(x,y);
        }
        int idx[F]={};
        for(int t=1;t<=cells;t++){
            int r=root(t);if(!r)continue;
            if(!idx[r]){
                faces.emplace_back();
                mark[t]=idx[r]=int(faces.size());
            }
            faces[idx[r]-1].push_back(t);
        }
        assert(!faces.empty()&&faces.size()<=MAXLEN);
        for(int j=0;j<length;++j)active[row[j]]=false;
    }
};

template <typename Seq> void rotate_low(Seq& s,int l){
    int best=0;
    for(int j=1;j<l;j++){
        if(s[j]>s[best])continue;
        int a=0;
        while(a<l&&s[(a+j)%l]==s[(a+best)%l])++a;
        if(a<l&&s[(a+j)%l]<s[(a+best)%l])best=j;
    }
    if(best)rotate(s.begin(),s.begin()+best,s.begin()+l);
}
struct Observation{
    vector<string> full,trimmed;
    vector<int> target;
    int classes=0;
    Observation(const Walk *p,int h,const Partition& map):full(h),trimmed(h),target(h){
        vector<Route> cycle(h);
        vector<int> order(h);
        for(int j=0;j<h;j++){
            cycle[j]=p[j].word;
            rotate_low(cycle[j],length);
            order[j]=j;
            for(int t=0;t<length;t++)for(int x:cuts[p[j].word[t]]){
                int y=map.mark[abs(x)];
                if(y)full[j].push_back(char(x<0?-y:y));
            }
        }
        sort(order.begin(),order.end(),[&](int a,int b){return cycle[a]<cycle[b];});
        int prev=-1;
        for(int i:order){
            if(prev<0||cycle[i]!=cycle[prev])classes++;
            target[i]=classes-1;prev=i;
        }
    }

    bool confused(unsigned drop,bool cyclic){
        const int h=int(full.size());
        for(int i=0;i<h;i++){
            string& s=trimmed[i];
            s.clear();
            for(signed char x:full[i]){
                if(drop>>(abs(x)-1)&1)continue;
                if(!s.empty()&&int(static_cast<signed char>(s.back()))==-x)s.pop_back();
                else s.push_back(char(x));
            }
            if(cyclic){
                size_t a=0;
                while(2*a<s.size() && int(static_cast<signed char>(s[a]))==-int(static_cast<signed char>(s[s.size()-1-a])))++a;
                if(a){s.resize(s.size()-a);s.erase(0,a);}
                rotate_low(s,int(s.size()));
            }
            for(int j=0;j<i;j++)if((!cyclic||target[j]!=target[i])&&s==trimmed[j])return true;
        }
        return false;
    }

    vector<unsigned> obligations(int f,bool cyclic){
        vector<unsigned> bad;
        if(cyclic&&classes==1)return bad;
        Figures& a=stats[cyclic];
        int h=int(full.size());
        a.ambiguous++;a.walks+=h;a.classes+=cyclic?classes:h;
        a.largest=max(a.largest,U64(h));
        a.largestFaces=max(a.largestFaces,U64(f));
        assert(!confused(0,cyclic));
        unsigned todo=(1u<<f)-1;
        for(int j=0;j<f;j++){
            a.visits++;
            if(confused(1u<<j,cyclic)){bad.push_back(1u<<j);todo^=1u<<j;}
        }
        if(todo && (todo&(todo-1))){
            a.visits++;
            if(confused(todo,cyclic)){
                // Proper submasks precede their supersets.
                unsigned s=0;
                for(;;){
                    s=(s-todo)&todo;
                    if(!s)break;
                    if(!(s&(s-1)))continue;
                    bool skip=false;
                    for(auto w:bad)if((w&s)==w){skip=true;break;}
                    if(skip)continue;
                    a.visits++;
                    if(s==todo||confused(s,cyclic))bad.push_back(s);
                }
            }
        }
        assert(!bad.empty());
        return bad;
    }
};

void packed(U32 v){
    while(v>=128){putc(int(v&127)|128,raw);v>>=7;}
    putc(int(v),raw);
}
void group(const Walk* t,int h){
    if(h==1)return;
    Partition face(t[0].sorted);
    Observation read(t,h,face);
    if(raw){packed(t[0].code);packed(h);packed(read.classes);}
    for(int mode=0;mode<2;mode++){
        vector<unsigned> need=read.obligations(int(face.faces.size()),mode);
        Figures& a=stats[mode];
        if(raw)packed(need.size());
        int sing=0,extra=0;
        for(unsigned b:need){
            int total=0,bill=0;
            for(unsigned s=b;s;s&=s-1){
                const auto& R=face.faces[countr_zero(s)];
                total+=int(R.size());
                for(int v:R)bill+=eligible[v];
            }
            assert(bill);
            if(total==1)sing++;
            if(total>1)extra++;
            a.width[popcount(b)]++;a.sizes[total]++;
            if(raw){
                packed(total);
                for(unsigned s=b;s;s&=s-1)
                    for(int v:face.faces[countr_zero(s)]){
#ifdef EXTENDED_FACE_WALKS
                        packed(v);
#else
                        putc(v,raw);
#endif
                    }
            }
        }
        a.costs[sing]++;
        a.mandatory+=(sing!=0);
        a.nontrivial+=(extra!=0);
        a.flats+=(extra!=0 && !sing);
    }
}
void show(const U64 *p,int n){
    for(int j=0;j<n;j++)if(p[j])printf(" %d:%llu",j,(unsigned long long)p[j]);
    puts("");
}
void census(){
    U64 groups=0,tied=0,accidental=0;
    vector<Walk> block;
    for(size_t i=0,j=0;i<tokens.size();i=j){
        j=i+1;
        while(j<tokens.size() && ((tokens[i]^tokens[j])>>32)==0)j++;
        if(j==i+1){groups++;continue;}
        block.clear();tied++;
        for(size_t a=i;a<j;a++)block.push_back(restore(U32(tokens[a])));
        sort(block.begin(),block.end(),[](auto& x,auto& y){
            return x.sorted!=y.sorted ? x.sorted<y.sorted : x.code<y.code;
        });
        int buckets=0;
        for(size_t a=0,b=0;a<block.size();a=b){
            b=a+1;
            while(b<block.size() && block[b].sorted==block[a].sorted)b++;
            group(block.data()+a,int(b-a));
            groups++;buckets++;
        }
        accidental+=buckets>1;
    }
    printf("base %zu %llu %llu %llu\n",tokens.size(),(unsigned long long)groups,(unsigned long long)tied,(unsigned long long)accidental);
    for(const auto& a:stats){
        printf("summary");
        for(U64 x:{a.ambiguous,a.walks,a.classes,a.mandatory,a.nontrivial,a.flats,a.largest,a.largestFaces,a.visits})printf(" %llu",(unsigned long long)x);
        puts("");
        show(a.costs,MAXLEN+1);show(a.width,MAXLEN+1);show(a.sizes,F);
    }
}
}
int main(int argc,char**argv){
    setup();
    if(argc>1){raw=fopen(argv[1],"wb");assert(raw);}
    int r[3]={n,n,n};
    size_t cnt=1;
    for(int i=1;i<=n;i++)cnt=cnt*(3*i)*(3*i-1)*(3*i-2)/i/i/i;
    tokens.reserve(cnt);
    walks(0,r,0,0,0);
    assert(cnt==tokens.size());
    sort(tokens.begin(),tokens.end());
    census();
    if(raw){int err=fclose(raw);assert(!err);}
    return 0;
}
