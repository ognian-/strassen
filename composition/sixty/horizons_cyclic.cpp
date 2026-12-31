// Count exact agreement orbits. A coarse key only rejects impossible matches.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <utility>
using namespace std;
using word=uint32_t;
struct census {
    int n;
    word mask;
    vector<pair<uint64_t,word>> words;
    word rot(word w,int j) const {return ((w>>j)|(w<<(n-j)))&mask;}
    int endpoint(word w)const{return popcount(w&0x55555555u)&1;}
    uint64_t coarse(word y)const {
        uint64_t t=endpoint(y)*16u+popcount(y)/2;
        for(int j=1;j<=min(n/2,10);++j)t=t*16+popcount(y^rot(y,j))/2;
        word z=y^rot(y,2%n);
        for(int j=1;j<=4;++j)t=t*16+popcount(y^rot(z,j%n))/2;
        return t;
    }
    void necklaces(int t,int p,word w){
        if(t==n){
            if(n%p==0 && popcount(w)%2==0) words.emplace_back(coarse(w),w);
            return;
        }
        word bit=(t<p)?0:((w>>(t-p))&1);
        necklaces(t+1,p,w|(bit<<t));
        if(!bit) necklaces(t+1,t+1,w|(1u<<t));
    }
    bool equal(word a,word b)const{
        word u=0,v=0;
        for(int i=0;i<=n/4;++i){
            word g=u,h=v;
            for(int j=i;j<=n/4;++j){
                for(int l=0;l<n;++l)
                    if(popcount(g^rot(u,l))!=popcount(h^rot(v,l))) return false;
                g^=rot(a,2*j);h^=rot(b,2*j);
            }
            u^=rot(a,2*i);v^=rot(b,2*i);
        }
        return true;
    }
    int run(){
        necklaces(0,1,0);
        sort(words.begin(),words.end());
        long pairs=0,ambiguous=0;
        word x=0,y=0;
        for(size_t i=0;i<words.size();++i)
            for(size_t j=i+1;j<words.size()&&words[i].first==words[j].first;++j){
                ++pairs;
                if(equal(words[i].second,words[j].second)){
                    ++ambiguous;
                    if(!x) {x=words[i].second;y=words[j].second;}
                }
            }
        cout<<n<<" "<<words.size()<<" "<<pairs<<" "<<ambiguous<<" "<<x<<" "<<y<<endl;
        return ambiguous>0;
    }
};
int main(int argc,char** argv){
    int bound=argc==1?24:atoi(argv[1]);
    if(bound>28||bound<2||bound%2)return 1;
    for(int n=2;n<=bound;n+=2){
        census C{n,(1u<<n)-1,{}};
        if(C.run())break;
    }
}
