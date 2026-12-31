/* Orbit transversal of all possible fifteen-read integral panels.
   Also complete all minors changing four slots of the old panel. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <assert.h>

typedef uint64_t word;
static unsigned bits[35], map[7][35], base[21];
static word queue[40320], basis[21];
static unsigned char visited[1<<21];

static void panels(void) {
    unsigned count=0, eligible=0;
    word mask=0;
    for (unsigned i=1;i<(1u<<21);++i) {
        mask ^= basis[__builtin_ctz(i)];
        if (__builtin_popcountll(mask)!=15) continue;
        count++;
        if (visited[i^(i>>1)]) continue;
        unsigned p[14]={0}, rank=0;
        for(word m=mask;m;m&=m-1) {
            unsigned row=bits[__builtin_ctzll(m)];
            while(row) {
                unsigned k=__builtin_ctz(row);
                if (!p[k]) {p[k]=row;rank++;break;}
                row ^= p[k];
            }
        }
        if(rank<14)continue;
        queue[0]=mask;
        visited[i^(i>>1)]=1;
        unsigned end=1;
        for(unsigned j=0;j<end;++j) for(unsigned k=0;k<7;++k) {
            word child=0;
            for(word m=queue[j];m;m&=m-1)
                child |= (word)1<<map[k][__builtin_ctzll(m)];
            unsigned idx=0;
            for(int t=0;t<21;t++) idx |= ((child>>base[t])&1)<<t;
            if(visited[idx]) continue;
            visited[idx]=1;
            assert(end<40320);
            queue[end++]=child;
        }
        printf("orbit %llu %u\n",(unsigned long long)mask,end);
        eligible+=end;
    }
    printf("count %u %u\n",count,eligible);
}

static int coeff[21][14];
#define FOUR(n,a,b,c,d) for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)for(int c=b+1;c<n;c++)for(int d=c+1;d<n;d++)
static int pair(int x,int y,int i,int j) {
    return coeff[x][i]*coeff[y][j]-coeff[x][j]*coeff[y][i];
}
static void changes(void) {
    int hist[1024]={0};
    FOUR(14,i,j,k,l) {
        FOUR(21,a,b,c,d) {
            int v=abs(pair(a,b,i,j)*pair(c,d,k,l)-pair(a,b,i,k)*pair(c,d,j,l)
                    +pair(a,b,i,l)*pair(c,d,j,k)+pair(a,b,j,k)*pair(c,d,i,l)
                    -pair(a,b,j,l)*pair(c,d,i,k)+pair(a,b,k,l)*pair(c,d,i,j));
            assert(v%8==0 && v/8<1024);
            if(!hist[v/8]++) printf("minor %d %d %d %d %d %d %d %d %d\n",v/8,i,j,k,l,a,b,c,d);
        }
    }
    for(int i=0;i<1024;i++) if(hist[i])printf("hist %d %d\n",i,hist[i]);
}
int main(void){
    for(int i=0;i<35;i++)assert(scanf("%u",&bits[i])==1);
    for(int i=0;i<7;i++)for(int j=0;j<35;j++)assert(scanf("%u",&map[i][j])==1);
    for(int i=0;i<21;i++){
        unsigned long long m;
        assert(scanf("%u %llu",&base[i],&m)==2);
        basis[i]=m;
        for(int j=0;j<14;j++)assert(scanf("%d",&coeff[i][j])==1);
    }
    panels();
    changes();
}
