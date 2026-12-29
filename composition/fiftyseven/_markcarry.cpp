// Read restricted sets of scaled residues at each depth. Forward and inverse
// test only the two new faces x_{h-1}=0, y_{h-1}=0. Both lower faces are
// permutations on h-1 bits. See the difference argument in the proof.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

using U = uint32_t;
using List = std::vector<U>;
struct Test {
    unsigned k,d,sides,stop;
    uint64_t cap,used=0;
    List hits,pass,slot,answer;
    std::vector<List> rows;
    bool stopped=false;
    List y;
    std::vector<uint8_t> high;
    bool sw(unsigned h,bool inv){
        if(d<=2 || h==d)return true;
        const U n=1u<<(h-1);
        U parity=0, linear=0;
        for(U i=0;i<n;++i){
            U t=y[i];
            U bit=((t>>h)^(inv ? (t>>(h-1)):0u))&1;
            U a=inv?t&(n-1):i;
            parity^=bit;
            linear^=a&(-bit);
            if(d>=5)high[a]=bit;
        }
        if(parity || (d>=4 && linear))return false;
        if(d<=4)return true;
        for(U m=1;m<n;m*=2)for(U p=0;p<n;p+=2*m)
            for(U j=p;j<p+m;++j)high[j+m]^=high[j];
        for(U a=0;a<n;++a)
            if(__builtin_popcount(a)>int(h+1-d)&&high[a])return false;
        return true;
    }
    bool visit(unsigned h){
        const U n=1u<<(h-1);
        if(used+n>cap){stopped=true;return true;}
        used+=n; hits[h]++;
        y[0]=0;
        for(U p=1,i=0;p<n;p*=2,i++)for(U j=0;j<p;++j)
            y[p+j]=y[j]+slot[i];
        if((sides&1)&&!sw(h,false))return false;
        if((sides&2)&&!sw(h,true))return false;
        pass[h]++;
        return extend(h,0);
    }
    bool extend(unsigned h,unsigned i){
        if(i>h){
            if(h==stop){
                for(unsigned j=0;j<=h;j++)answer.push_back(slot[j]);
                return true;
            }
            return visit(h+1);
        }
        U m=1u<<h,old=slot[i];
        if(i==h)old=0;
        U tried=0;
        for(U x:rows[i]){
            if((x&(m-1))!=old)continue;
            U b=(x>>h)&1;
            if(tried>>b&1)continue;
            tried|=1u<<b;slot[i]=old+b*m;
            if(extend(h,i+1))return true;
            if(tried==3)break;
        }
        slot[i]=old;
        return false;
    }
    void run(){
        assert(d>0&&d<=stop&&stop<k&&k<=26&&stop<=23);
        slot.resize(k);rows.resize(k);hits.resize(k);pass.resize(k);
        y.resize(1u<<(stop-1));high.resize(y.size());
        for(unsigned i=0;i<k;i++){
            int q;std::cin>>q;
            while(q--){U v;std::cin>>v;rows[i].push_back(v<<i);}
            if(i<d)slot[i]=1<<i;
        }
        visit(d);
        std::cout<<k<<" "<<d<<" "<<sides<<" "<<stop<<" "<<used<<" "<<stopped;
        for(U j=d;j<=stop;j++)std::cout<<" "<<hits[j]<<" "<<pass[j];
        for(U j:answer)std::cout<<" "<<j;
        std::cout<<std::endl;
    }
};
int main(){
    for(;;){
        Test a;
        if(!(std::cin>>a.k>>a.d>>a.sides>>a.stop>>a.cap))return 0;
        a.run();
    }
}
