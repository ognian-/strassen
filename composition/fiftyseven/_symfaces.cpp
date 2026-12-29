// Orbit enumeration. Full oriented, anchored edge multisets remain the equality test.
#define EXTENDED_FACE_WALKS
#define main unquotiented_main
#include "_allfaces.cpp"
#undef main

namespace {
constexpr int T=12;
int action[T][E],compose[T][T];
using Vector=array<U32,T>;
Vector delta[E];

void symmetries(){
    for(int j=0;j<T;j++){
        bool visited[E]={};
        for(int e=0;e<links;e++){
            int t=readnumber();
            assert(t>=0&&t<links&&!visited[t]&&(j||e==t));
            visited[t]=true;
            action[j][e]=t;
            delta[e][j]=salt[t];
        }
    }
    for(int i=0;i<T;i++)for(int j=0;j<T;j++){
        int k=0;
        for(;k<T;k++){
            int e=0;
            while(e<links&&action[k][e]==action[i][action[j][e]])++e;
            if(e==links)break;
        }
        assert(k<T);compose[i][j]=k;
    }
}

void sample(int v,int *remaining,int depth,U32 code,const Vector& key){
    if(depth==length){
        for(int j=1;j<T;j++)if(key[j]<key[0])return;
        tokens.push_back((U64(key[0])<<32)|code);
        return;
    }
    for(int d=0;d<3;d++)if(remaining[d]){
        --remaining[d];int e=edge[v][d];assert(e>=0);
        Vector next;
        for(int j=0;j<T;j++)next[j]=key[j]+delta[e][j];
        U32 value= n==7 && !depth ? 0 : 3*code+d;
        sample(dest[e],remaining,depth+1,value,next);
        ++remaining[d];
    }
}
unsigned distinct(const Route& row){
    Vector p{};
    for(int i=0;i<length;i++){
        for(int j=0;j<T;j++)p[j]+=delta[row[i]][j];
    }
    unsigned stab=1;
    for(int j=1;j<T;j++)if(p[j]==p[0]){
        Route copy{};
        for(int i=0;i<length;i++)copy[i]=action[j][row[i]];
        sort(copy.begin(),copy.begin()+length);
        if(copy<row)return 0;
        if(copy==row)stab|=1u<<j;
    }
    if(stab==1)return (1<<T)-1;
    unsigned seen=0,u=0;
    for(int i=0;i<T;i++)if(!(seen>>i&1)){
        u|=1u<<i;
        for(unsigned s=stab;s;s&=s-1)seen|=1u<<compose[i][countr_zero(s)];
    }
    assert(popcount(u)*popcount(stab)==T);
    return u;
}

U64 exact=0,expanded=0,ambiguous=0,ambWalks=0,orbits=0;
U64 freq[T+1]={};
void accept(const Walk *p,int h){
    unsigned images=distinct(p[0].sorted);
    if(!images)return;
    int a=popcount(images);
    freq[a]++;
    exact+=U64(a)*h;expanded+=a;orbits++;
    if(h==1)return;
    ambiguous+=a;ambWalks+=U64(a)*h;
    if(raw)packed(images);
    group(p,h);
}

void traverse(){
    vector<Walk> block;
    for(size_t i=0,j=0;i<tokens.size();i=j){
        j=i+1;
        while(j<tokens.size() && ((tokens[i]^tokens[j])>>32)==0)j++;
        block.clear();
        for(size_t t=i;t<j;t++)block.push_back(restore(U32(tokens[t])));
        if(block.size()==1){accept(block.data(),1);continue;}
        sort(block.begin(),block.end(),[](auto& x,auto& y){
            return x.sorted!=y.sorted ? x.sorted<y.sorted : x.code<y.code;
        });
        for(size_t a=0,b=0;a<block.size();a=b){
            b=a+1;
            while(b<block.size() && block[b].sorted==block[a].sorted)b++;
            accept(block.data()+a,int(b-a));
        }
    }
    printf("base %zu",tokens.size());
    for(U64 x:{exact,expanded,ambiguous,ambWalks,orbits})printf(" %llu",(unsigned long long)x);
    puts("");show(freq,T+1);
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
    symmetries();
    if(argc>1){raw=fopen(argv[1],"wb");assert(raw);}
    int r[3]={n,n,n};
    size_t cnt=1;
    for(int i=1;i<=n;i++)cnt=cnt*(3*i)*(3*i-1)*(3*i-2)/i/i/i;
    tokens.reserve(cnt/11+20000);
    sample(0,r,0,0,{});
    sort(tokens.begin(),tokens.end());
    traverse();
    assert(exact==cnt);
    if(raw){int err=fclose(raw);assert(!err);}
    return 0;
}
