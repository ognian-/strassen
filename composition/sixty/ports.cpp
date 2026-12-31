// At one inner site choose three incident edge entries to complete the six fixed port sums.
#include <bit>
#include <cstdio>

int main() {
    unsigned v[12];
    while (std::scanf("%u", v) == 1) {
        for (int i=1;i<12;++i)
            if (std::scanf("%u",v+i)!=1) return 1;
        // First five ports form a basis, then three entries completing the local space.
        const int picks[8]={0,1,2,3,4,0,1,3};
        unsigned span[256]={};
        for(int i=0;i<8;i++){
            int t=picks[i];
            unsigned w=v[2*t]^(i<5?v[2*t+1]:0u);
            for (int j=0;j<(1<<i);j++) span[j+(1<<i)] = span[j]^w;
        }
        // Edges 01 02 03 12 13 23. First incidence at the smaller endpoint.
        const int shift[6]={0,0,0,0,1,2+8};
        int cost[6][256];
        for(int i=0;i<6;i++) for(int j=0;j<256;j++){
            unsigned s=span[j^shift[i]];
            cost[i][j]=std::popcount(s)+std::popcount(s^v[2*i]^v[2*i+1]);
        }
        int best=205, a=0,b=0,c=0,count=0;
        for(int x=32;x<256;x++)for(int y=32;y<256;y++){
            if((x^y)<32) continue;
            int first=cost[0][x]+cost[1][y]+cost[2][x^y];
            for(int z=32;z<256;z++){
                if((x^z)<32 || (y^z)<32 || (x^y^z)<32) continue;
                int t=first+cost[3][z]+cost[4][x^z]+cost[5][y^z];
                if(t<best){best=t;a=x;b=y;c=z;count=0;}
                if(t==best) ++count;
            }
        }
        std::printf("%d %d %u %u %u\n",best,count,span[a],span[b],span[c]);
    }
}
