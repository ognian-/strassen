// Multiplicities on at most two lines. Compare exact sorted degree classes.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <vector>
using namespace std;
using Model=array<int,10>;
// outside: a thin, x+y+z heavy; first line: b thin, u+v heavy,
// second line: c thin, w heavy. The optional common point has weight h.
struct Row {
    array<unsigned,7> profile{};
    Model model;
};
static vector<Row> table;
static int sq(int x){return x*x;}
static void add(int n,Model M){
    auto [a,x,y,z,b,u,v,c,w,h]=M;
    int B=b+u+v, C=c+w;
    int X=sq(x)+sq(y)+sq(z)+a;
    int Y=sq(u)+sq(v)+b;
    int Z=sq(w)+c;
    int S=X+Y+Z+sq(h);
    assert(n==a+x+y+z+B+C+h);
    unsigned entries[10];int t=0;
    auto put=[&](int size,int double_degree){
        if(!size)return;
        assert(!(double_degree&1)&&double_degree>0);
        entries[t++]=(double_degree<<8)+size;
    };
    put(a,sq(n-1)-S+1);
    for(int k:{x,y,z})put(k,sq(n-k)-S+sq(k));
    put(b,sq(n-1)-X-Z-sq(B+h-1));
    for(int k:{u,v})put(k,sq(n-k)-X-Z-sq(B+h-k));
    put(c,sq(n-1)-X-Y-sq(C+h-1));
    put(w,sq(n-w)-X-Y-sq(C+h-w));
    put(h,sq(n-h)-X-sq(B)-sq(C));
    sort(entries,entries+t);
    Row row{};row.model=M;
    int end=0;
    for(int j=0;j<t;j++) {
        if(end && (entries[j]>>8)==(row.profile[end-1]>>8))
            row.profile[end-1]+=entries[j]&255;
        else {assert(end<7);row.profile[end++]=entries[j];}
    }
    table.push_back(row);
}
static void generate(int n){
    table.clear();
    // General position. At most two repeated classes unless every class is repeated.
    for(int x=0;x<=n;x++)if(x!=1)
    for(int y=0;y<=x && x+y<=n;y++)if(y!=1)
    for(int z=0;z<=y && x+y+z<=n;z++)if(z!=1) {
        int a=n-x-y-z;
        if(!((z && a)||a+!!x+!!y+!!z<3))add(n,{a,x,y,z,0,0,0,0,0,0});
    }
    // One line. Only one repeated class may lie off it.
    for(int A=1;A<=n-3;A++)
    for(int x=0;x<=A;x++)if(x!=1)
    for(int u=0;u<=n-A;u++)if(u!=1)
    for(int v=0;v<=u && A+u+v<=n;v++)if(v!=1){
        if(x&&x<A&&v)continue;
        int b=n-A-u-v;
        if(b+!!u+!!v>=3)add(n,{A-x,x,0,0,b,u,v,0,0,0});
    }
    // Two lines. Their private sides have at most one repeated class each.
    for(int h=0;h<=n-4;h++){
        int bound=2+!h;
        for(int B=bound;2*B+h<=n;B++)
        for(int C=B;B+C+h<=n;C++){
            int A=n-B-C-h;
            for(int x=0;x<=(h?0:A);x++)if(x!=1)
            for(int u=0;u<=(x?0:B-bound+1);u++)if(u!=1)
            for(int w=0;w<=(x?0:C-bound+1);w++)if(w!=1){
                if(B==C&&u>w)continue;
                if(A&&!x&&h>1&&u&&w)continue;
                add(n,{A-x,x,0,0,B-u,u,0,C-w,w,h});
            }
        }
    }
}
int main(){
    int upper;
    assert(scanf("%d",&upper)==1 && upper<128);
    for(int n=3;n<=upper;n++) {
        generate(n);
        sort(table.begin(),table.end(),[](auto const&a,auto const&b){return a.profile<b.profile;});
        int collisions=0;
        for(size_t i=1;i<table.size();i++)if(table[i].profile==table[i-1].profile){
            ++collisions;
            if(collisions<=10){
                printf("c %d",n);
                for(auto j:{i-1,i}) for(int q:table[j].model)printf(" %d",q);
                printf("\n");
            }
        }
        printf("s %d %zu %d\n",n,table.size(),collisions);
        fflush(stdout);
        if(collisions)break;
    }
}
