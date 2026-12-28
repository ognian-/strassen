/* Prefix and completion prices on the 52 public packet labels. Each projection
   keeps actual labels, including restrictions with no extension to a larger set. */
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

enum {N=72270, MAX=128, INF=10000, LIM=1<<18};
typedef unsigned long long Word;
static int id[LIM], cut[MAX][N], low[N], high[N], worst[N], ref[N];
static Word words[N];
static int cost[N], masks[N], idx[4097], letter[12], size[MAX];
static short *floorcost[4096];
typedef struct {int num, val[3], word[4], A[3], C[3];} Record;
static Record tab[8][8][8], chains[8][8];
static int compress(int a, int c){
    int r=0;
    for(int j=1;a;a&=a-1,j*=2)if ((a&-a)&c)r|=j;
    return r;
}
static int slot(Word w){
    unsigned k=(unsigned)((w*11400714819323198485ull)>>(64-18));
    while(id[k] && words[id[k]-1]!=w)k=(k+1)%LIM;
    return k;
}
static void save(Record *R,int k,int v,int i,int j,int a,int c){
    if (!R->word[k] || v>R->val[k]){
        R->val[k]=v;
        R->word[k]=i;
        if(k==2)R->word[3]=j;
        R->A[k]=a;
        R->C[k]=c;
    }
}
static void emit(Record *r,int h,int q,int p) {
    if(!r->num)return;
    printf("%d %d %d %d",h,q,p,r->num);
    for(int i=0;i<3;i++)printf(" %d %d %d %d",r->val[i],r->word[i],r->A[i],r->C[i]);
    printf(" %d\n",r->word[3]);
}
int main(void){
    for(int i=0;i<MAX;i++)size[i]=__builtin_popcount(i);
    for(int i=0;i<N;i++){
        assert(scanf("%d %d %llu",&masks[i],&cost[i],&words[i])==3);
        assert(abs(cost[i])<INF/3 && (i==0 || masks[i]>=masks[i-1]));
        idx[masks[i]+1]++;
        id[slot(words[i])]=i+1;
    }
    for(int i=1;i<=4096;i++)idx[i]+=idx[i-1];
    for(int m=0;m<4096;m++){
        int beg=idx[m],end=idx[m+1];
        if(beg==end)continue;
        int all=(1<<__builtin_popcount(m))-1;
        assert(all<MAX);
        floorcost[m]=malloc(sizeof(short)*(end-beg)*(all+1));
        assert(floorcost[m]);
        for(int i=beg;i<end;i++){
            int n=0;
            for(Word v=words[i];v;v&=v-1)letter[n++]=__builtin_ctzll(v);
            assert((1<<n)-1==all);
            Word z[MAX]={0};
            for(int a=0;a<=all;a++){
                if(a)z[a]=z[a&(a-1)]|(1ull<<letter[__builtin_ctz(a)]);
                cut[a][i]=id[slot(z[a])]-1;
                assert(cut[a][i]>=0);
            }
        }
        for(int c=0;c<=all;c++){
            for(int i=beg;i<end;i++)low[cut[c][i]]=INF;
            for(int i=beg;i<end;i++){
                int y=cut[c][i];
                if(cost[i]<low[y])low[y]=cost[i];
            }
            short *v=floorcost[m]+c*(end-beg);
            for(int i=beg;i<end;i++)v[i-beg]=low[cut[c][i]];
        }
        if(all<3)continue;
        for(int c=0;c<all;c++){
            Record *B=&chains[size[all]][size[c]];
            short *target=floorcost[m]+c*(end-beg);
            for(int i=beg;i<end;i++){
                worst[i]=0;ref[cut[c][i]]=-1;
            }
            int hardest=0,who=0,where=0,lower=-1,fav=0,first=0;
            for(int a=1;a<all;a++){
                int sub=masks[cut[a][beg]],d=idx[sub],p=a&c;
                short *base=floorcost[sub]+compress(a,c)*(idx[sub+1]-d);
                short *finish=floorcost[m]+(a|c)*(end-beg);
                Record *R=&tab[size[all^a]][size[c^p]][size[p]];
                int count=0;
                for(int i=beg;i<end;i++){
                    int y=cut[c][i]; low[y]=-1; high[y]=-1;
                }
                /* Initially store a minimizing representative for each conditional
                   deficit; reuse those arrays afterwards for the incremental range. */
                for(int i=beg;i<end;i++)if(cost[i]==target[i-beg]){
                    int y=cut[c][i],s=cut[a][i],b=cost[s]-base[s-d];
                    assert(b>=0);
                    if(b>worst[i])worst[i]=b;
                    int j=low[y];
                    if(j<0 || cost[cut[a][j]]>cost[s])low[y]=i;
                    if(b>hardest || !who)hardest=b,who=i,where=a;
                    save(R,1,b,i,0,a,c);
                }
                for(int i=beg;i<end;i++){
                    int y=cut[c][i],j=low[y];
                    if(j<0)continue;
                    count++;
                    low[y]=-1;
                    int s=cut[a][j],b=cost[s]-base[s-d];
                    save(R,0,b,j,0,a,c); if(b>lower)lower=b,fav=j,first=a;
                }
                for(int i=beg;i<end;i++)if(cost[i]==finish[i-beg]){
                    int y=cut[c][i],b=cost[i]-cost[cut[a][i]],j=low[y],k=high[y];
                    if(j<0 || b<cost[j]-cost[cut[a][j]])low[y]=i;
                    if(k<0 || b>cost[k]-cost[cut[a][k]])high[y]=i;
                }
                for(int i=beg;i<end;i++){
                    int y=cut[c][i],j=low[y],k=high[y];
                    if(j<0)continue;
                    low[y]=-1;
                    int b=cost[k]-cost[cut[a][k]]-cost[j]+cost[cut[a][j]];
                    save(R,2,b,j,k,a,c);
                }
                R->num+=count;
            }
            for(int i=beg;i<end;i++)if(cost[i]==target[i-beg]){
                int y=cut[c][i];
                if(ref[y]<0 || worst[i]<worst[ref[y]])ref[y]=i;
            }
            int upper=-1,opt=0;
            for(int i=beg;i<end;i++){
                int j=ref[cut[c][i]];assert(j>=0);
                if(worst[j]>upper)upper=worst[j],opt=j;
            }
            save(B,0,upper,opt,0,-1,c);
            save(B,1,hardest,who,0,where,c); save(B,2,lower,fav,0,first,c);
            B->num++;
        }
    }
    for(int h=1;h<=7;h++)for(int q=0;q<7;q++){
        for(int p=0;p<7;p++)emit(&tab[h][q][p],h,q,p);
        emit(&chains[h][q],h,q,-1);
    }
    return 0;
}
