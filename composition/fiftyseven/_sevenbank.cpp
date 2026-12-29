// Check every original orientation of each face-obligation system.
// Input tables use the same site labels as the Python reader.
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>

using namespace std;

namespace {
using U32=uint32_t;
using Flag=uint64_t;
FILE *raw;
int num(){
    int v=0;
    assert(scanf("%d",&v)==1);
    return v;
}
U32 load(int c){
    U32 w=0;
    for(int k=0;;k+=7){
        assert(c>=0&&k<=28);
        w|=U32(c&127)<<k;
        if(c<128)return w;
        c=getc(raw);
    }
}
U32 next(){return load(getc(raw));}

struct Bank{
    int size=0,base=0;
    Flag slots=0;
    uint64_t counts[4][7]={},traffic[4][7]={};
    bool first=true,redirect=true,earlier=true;
    void tally(const Flag* ok,U32 id,unsigned g,int n,int f,int code){
        for(int j=0;j<4;j++){
            Flag v=slots&ok[j];
            int t=v?countr_zero(v)-base:size;
            counts[j][t]++;traffic[j][t]+=n;
            if(first&&j==2&&!v){
                printf("failure %d %u %u %d %d\n",code,id,g,n,f);
                first=false;
            }
            if(j==2&&redirect&&(ok[3]&slots)&&
               (!v||countr_zero(ok[3]&slots)<countr_zero(v))){
                printf("larger %d %u %u %d %d\n",code,id,g,n,f);
                redirect=false;
            }
            if(j==2&&earlier&&(ok[1]&slots)&&
               (!v||countr_zero(ok[1]&slots)<countr_zero(v))){
                printf("earlier %d %u %u %d %d\n",code,id,g,n,f);
                earlier=false;
            }
        }
    }
    void show(){
        for(int j=0;j<4;j++){
            for(int t=0;t<=size;t++)printf(" %llu",(unsigned long long)counts[j][t]);
            for(int t=0;t<=size;t++)printf(" %llu",(unsigned long long)traffic[j][t]);
            puts("");
        }
    }
};
Bank bank[10];
Flag mark[12][295];
int image[12][295];
struct Requirement{int count,site[295];};
struct Board{
    int sizes[2]={};
    Requirement needed[2][80];
    void read(int m){
        for(int j=0;j<2;j++){
            sizes[j]=next();assert(sizes[j]<=80);
            for(int k=0;k<sizes[j];k++){
                auto& a=needed[j][k];
                a.count=next();
                assert(a.count>0&&a.count<=m);
                for(int l=0;l<a.count;l++){
                    a.site[l]=next();
                    assert(a.site[l]>0&&a.site[l]<=m);
                }
            }
        }
    }
    void test(int g,Flag* ok){
        ok[0]=ok[1]=ok[3]=~Flag(0);
        for(int j=0;j<2;j++)for(int k=0;k<sizes[j];k++){
            const auto& a=needed[j][k];
            Flag q=mark[g][a.site[0]];
            if(a.count==1)ok[3]&=q;
            else for(int t=1;t<a.count;t++)q|=mark[g][a.site[t]];
            ok[j]&=q;
        }
        ok[2]=ok[0]&ok[1];
    }
};
}

int main(int argc,char**argv){
    assert(argc==2);
    raw=fopen(argv[1],"rb");assert(raw);
    int m=num(),b=num(),offset=0;
    assert(m<=294&&b<=10);
    for(auto& row:image)for(int i=1;i<=m;i++){
        row[i]=num();
        assert(row[i]>0&&row[i]<=m);
    }
    Flag flags[295]={};
    for(int i=0;i<b;i++){
        Bank& v=bank[i];
        v.base=offset;v.size=num();
        assert(v.size>0&&v.size<=6&&offset+v.size<=64);
        v.slots=((Flag(1)<<v.size)-1)<<offset;
        for(int j=0;j<v.size;j++){
            int h=num();Flag bit=Flag(1)<<offset;
            for(int u=0;u<h;u++){
                int t=num();
                assert(t>0&&t<=m&&!(flags[t]&bit));
                flags[t]|=bit;
            }
            offset++;
        }
    }
    for(int g=0;g<12;g++)for(int i=1;i<=m;i++)mark[g][i]=flags[image[g][i]];
    Board active;
    unsigned expanded=0,total=0;
    for(int c=getc(raw);c!=EOF;c=getc(raw)){
        unsigned w=load(c);U32 id=next();int n=next(),f=next();
        assert(w>0&&w<4096&&n>1&&f>0&&f<=n);
        active.read(m);
        for(unsigned t=w;t;t&=t-1){
            Flag ok[4];
            unsigned g=countr_zero(t);
            active.test(g,ok);
            for(int i=0;i<b;i++)bank[i].tally(ok,id,g,n,f,i);
            expanded++;
            total+=n;
        }
    }
    assert(!ferror(raw));
    assert(!fclose(raw));
    printf("total %u %u\n",expanded,total);
    for(int i=0;i<b;i++)bank[i].show();
}
