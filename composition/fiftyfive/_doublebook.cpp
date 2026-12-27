#include <algorithm>
#include <vector>
#include <cassert>
// For each local ordered pair (sentinel n means no increment), return the
// maximum of six times augmented gain minus five times total Kraft load.
extern "C" void scores(int n,const int *active,int *out) {
    const int bound=4*n+1, neg=-50000;
    std::vector<int> data(4*bound,neg),next(4*bound,neg);
    for(int x=0;x<=n;x++) for(int y=x;y<=n;y++){
        std::fill(data.begin(),data.end(),neg);
        data[0]=0;
        for(int i=0;i<n;i++){
            std::fill(next.begin(),next.end(),neg);
            for (int p=0;p<4;p++) for(int b=0;b<=int(i+1<n&&active[i+1]);b++){
                int gain=(p&1)?3:(b||p)?1:active[i]?2:0;
                int load=(p&1)?4:gain==2?2:0;
                int delta=6*(1+(i==x)+(i==y))*gain-5*load;
                int *src=data.data()+p*bound;
                int *dest=next.data()+((p&1)*2+b)*bound+load;
                for(int j=0;j<=4*i;j+=2)dest[j]=std::max(dest[j],src[j]+delta);
            }
            next.swap(data);
        }
        for(int s=0;s<bound;s++){
          out[(x*(n+1)+y)*bound+s]=data[s];
          out[(y*(n+1)+x)*bound+s]=data[s];
        }
    }
}
