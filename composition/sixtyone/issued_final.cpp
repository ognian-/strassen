// Deterministic proposals for four free rows. Verify every physical path independently.
using Bit = unsigned long long;
static Bit m[71][256][2],bits[4][2];
static int n[71], chosen[71], calls, reached,limit;
static unsigned seed;
static inline unsigned random4(){seed ^= seed<<13;seed ^= seed>>17;seed ^= seed<<5;return seed&15;}
static bool solve(int k){
    if(k>reached)reached=k;
    if(k==71)return true;
    if(++calls>limit)return false;
    int mask=65535;
    for(int i=0;i<n[k];++i){
        int q=0;
        Bit a=m[k][i][0],b=m[k][i][1];
        for(int p=0;p<4;++p)q|=__builtin_parityll((a&bits[p][0])^(b&bits[p][1]))<<p;
        mask&=~(1<<q);
        if(!mask)return false;
    }
    int t=random4(),h=(random4()|1);
    for(int i=0;i<16;++i){
        int c=(t+i*h)&15;
        if(!(mask>>c&1))continue;
        chosen[k]=c;
        for(int p=0;p<4;++p){
            Bit &x=bits[p][k/64];
            x=(x&~(1ULL<<(k%64)))|(Bit((c>>p)&1)<<(k%64));
        }
        if(solve(k+1))return true;
        if(calls>limit)return false;
    }
    return false;
}
extern "C" int run(Bit *data,int count,int *out,int budget,int which){
    for(int i=0;i<71;++i)n[i]=0;
    for(int i=0;i<count;++i){
        int p=data[3*i];
        if(p<0||p>=71||n[p]>=256)return -1;
        Bit* e=m[p][n[p]++];
        e[0]=data[3*i+1]; e[1]=data[3*i+2];
    }
    seed=which; calls=0;limit=budget;reached=0;
    bool ok=solve(0);
    if(ok)for(int i=0;i<71;++i)out[i]=chosen[i];
    out[71]=calls;
    return reached;
}
