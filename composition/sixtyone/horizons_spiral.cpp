#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
using namespace std;
using Word=unsigned __int128;
using U=uint64_t;
struct Pair {
    int a[91],b[91];
    Word diff=0;
};
constexpr int N=544;
constexpr int T=9;
struct Mask {
    U m[T]={};
    void clear(int i){m[i/64]&=~(1ULL<<(i%64));}
};
static Pair rows[N];
static Mask yes[91];
static int order[91];
static int y[12];
static U nodes[12];
int nextbit(Word x){
    if(U(x))return countr_zero(U(x));
    return 64+countr_zero(U(x>>64));
}
bool erased(const Pair& r,int k) {
    // At most five mismatches can be repaired. Keep their two endpoint
    // colours. Reversing the arrow convention preserves the test.
    int a[5],b[5],n=0;
    for(int i=0;i<k;i++){
        int j=y[i];
        if((r.diff>>j)&1){
            if(n>=5)return false;
            a[n]=r.a[j];b[n]=r.b[j];n++;
        }
    }
    if(n<=1)return true;
    if(n==2)return a[0]==b[1]||a[1]==b[0];
    if(n==3){
        for(int i=0;i<n;i++)
            if((a[i]==b[(i+1)%3]||a[i]==b[(i+2)%3])&&
               (b[i]==a[(i+1)%3]||b[i]==a[(i+2)%3]))return true;
        return false;
    }
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)
        if(a[i]==b[j]){
            if(a[j]==b[i]){
                if(i>j)continue;
                for(int u=0;u<n;u++)if(u!=i&&u!=j)
                    for(int v=0;v<n;v++)if(v!=i&&v!=j&&a[u]==b[v]&&(n==4||a[v]==b[u]))return true;
            }else if(n==4){
                for(int u=0;u<n;u++)if(a[j]==b[u]&&a[u]==b[i])return true;
            }
        }
    return false;
}

#ifdef GAIN
// Only called after every nominal comparison passes. The nonzero values in
// this board are even integers of magnitude at most fourteen.
bool price_with_gain(int k){
    Pair r;
    for(int i=0;i<N;i++)for(int x=1;x<=7;x++)for(int z=1;z<=7;z++){
        if(x==z)continue;
        r.diff=0;
        for(int p=0;p<k;p++){
            int j=y[p];
            r.a[j]=rows[i].a[j]*x;
            r.b[j]=rows[i].b[j]*z;
            if(r.a[j]!=r.b[j])r.diff|=Word(1)<<j;
        }
        if(erased(r,k))return false;
    }
    return true;
}
#endif

template<int remaining>
bool search(int m, int lo,Mask none, Mask one,Word permit) {
    nodes[m]++;
    if constexpr(remaining<=2) {
        for(int i=0;i<T;i++){
            U v=none.m[i];
            if(remaining==1&&v)return false;
            if(remaining==1)v=one.m[i];
            while(v){
                permit &= rows[i*64+countr_zero(v)].diff;
                if(!permit)return false;
                v&=v-1;
            }
        }
    }
    if constexpr(remaining==1){
        // Each existing failure has to be changed by the new reading.
        // Retest that failed comparison before trying any new candidate.
        while(permit){
            int c=nextbit(permit);
            y[m]=c;
            bool works=true;
            for(int i=0;i<N;i++) if(erased(rows[i],m+1)){
                if(erased(rows[i],m))permit &= rows[i].diff;
                works=false;
                break;
            }
            if(works) {
#ifdef GAIN
                if(price_with_gain(m+1))return true;
#else
                return true;
#endif
            }
            permit &= ~(Word(1)<<c);
        }
    }else{
        while(permit){
            int c=nextbit(permit);
            y[m]=c;
            Mask p,q;
            for(int i=0;i<T;i++){
                p.m[i]=none.m[i]&~yes[c].m[i];
                q.m[i]=one.m[i]^((one.m[i]^none.m[i])&yes[c].m[i]);
            }
            if(search<remaining-1>(m+1,lo,p,q,permit))return true;
            permit&=permit-1;
        }
    }
    return false;
}
int main(){
    for(int i=0;i<N;i++)
        for(int j=0;j<91;j++){
            auto& x=rows[i];
            cin>>x.a[j]>>x.b[j];
            if(x.a[j]!=x.b[j]){
                x.diff|=Word(1)<<j;
                yes[j].m[i/64]|=1ULL<<(i%64);
            }
        }
    assert(cin);
    for(int i=0;i<91;i++)cin>>order[i];
    Mask a,b;
    for(int i=0;i<N;i++)a.m[i/64]|=1ULL<<(i%64);
    for(int k=5;k<=7;k++){
        fill_n(nodes,12,0);
        auto p=(Word(1)<<91)-1;
        bool ok=k==5?search<5>(0,0,a,b,p):k==6?search<6>(0,0,a,b,p):search<7>(0,0,a,b,p);
        cout<<k<<" "<<ok;
        for(int i=0;i<k;i++)cout<<" "<<nodes[i];
        if(ok)for(int i=0;i<k;i++)cout<<" "<<order[y[i]];
        cout<<endl;
        if(ok)break;
    }
}
