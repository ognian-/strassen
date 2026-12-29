// Exhaustive maximum of the smaller normalized volume on two grids.
// Input is an integer upper bound in positive-semidefinite order.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <cmath>
#include <algorithm>
#include <array>
#include <vector>
using namespace std;
using Z=int64_t;
using W=__int128_t;
constexpr int N=128,D=14;
constexpr Z unit=Z(1)<<50;
struct Board { Z g[2][N][N]; };
Board layer[D+1];
struct Node{int i;double r;};
int n,d,pick[D];
long long ceiling,calls,leaves,depth[D+1];
double goal;
void scan(int dep,const int *active,int count,double a,double b){
    if(calls>ceiling)return;
    ++calls;++depth[dep];
    auto &g=layer[dep].g;
    auto &y=layer[dep+1].g;
    Node order[N];
    double limit=goal*goal;
    int rem=d-dep;
    for(int t=0;t<count;t++){
        int i=active[t];
        double u=g[0][i][i]*0x1p-50,v=g[1][i][i]*0x1p-50;
        assert(u>0&&v>0&&u<=1.001&&v<=1.001);
        order[t]={i,u*v};
    }
    sort(order,order+count,[](auto x,auto y){return x.r!=y.r?x.r>y.r:x.i<y.i;});
    for(int k=0;k+rem<=count;k++){
        if(calls>ceiling)return;
        double bound=a*b;
        for(int j=k;j<k+rem-1;j++)bound*=order[j].r;
        if(bound*order[k+rem-1].r<limit)return;
        int i=pick[dep]=order[k].i;
        double c=a*(g[0][i][i]*0x1p-50);
        double e=b*(g[1][i][i]*0x1p-50);
        if(rem==1){
            if(min(c,e)>=goal){
                ++leaves;printf("leaf");
                for(int q=0;q<d;q++)printf(" %d",pick[q]);
                printf("\n");
            }
            continue;
        }
        // Every further row of a successful solution has to pass together
        // with the largest rem-1 terms of this suffix.
        while(count>k+rem&&bound*order[count-1].r<limit)--count;
        int L[N],size=0;
        for(int j=k+1;j<count;j++)L[size++]=order[j].i;
        // Upper Schur complements by exact integer division. Each rounded
        // off-diagonal or diagonal errs by <1. Adding size*I pays for all.
        for(int h=0;h<2;h++){
            Z pivot=g[h][i][i];
            for(int j=0;j<size;j++){
                int x=L[j];
                Z u=g[h][x][i];
                for(int l=0;l<=j;l++){
                    int z=L[l];
                    Z value=g[h][x][z]-Z(W(u)*g[h][i][z]/pivot);
                    if(j==l)value+=size;
                    y[h][x][z]=y[h][z][x]=value;
                }
            }
        }
        scan(dep+1,L,size,c,e);
    }
}
int main(){
    if(scanf("%d%d%lf%lld",&n,&d,&goal,&ceiling)!=4)return 2;
    assert(n<=N&&d<=D&&d>0&&d<=n&&goal>0x1p-90&&goal<=1);
    int ix[N];
    for(int i=0;i<n;i++)ix[i]=i;
    for(int h=0;h<2;h++)for(int i=0;i<n;i++)for(int j=0;j<n;j++){
        long long a;
        if(scanf("%lld",&a)!=1)return 3;
        assert(abs(a)<=unit+1024);
        layer[0].g[h][i][j]=a;
    }
    scan(0,ix,n,1,1);
    printf("end %lld %lld",calls,leaves);
    for(int i=0;i<d;i++)printf(" %lld",depth[i]);
    printf("\n");
}
