// Orbit minima for arbitrary assignments of three active meridians.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
using namespace std;

constexpr int n = 96, count3 = n*n*n;
int invs[n], pr[n][n], tr[n], cls[n];
using State = array<int,4>;
using Signature = array<int,4>;
int id(const State& a){return (a[1]*n+a[2])*n+a[3];}
State triple(int i){return {0,i/(n*n),i/n%n,i%n};}

vector<vector<int>> gen;
vector<int> u,v;
State moveby(State s,const vector<int>& g){
    for(auto itr=g.rbegin();itr!=g.rend();++itr){
        int i=abs(*itr), a=s[i], b=s[i+1];
        if(*itr>0){
            s[i]=pr[pr[invs[a]][b]][a];
            s[i+1]=a;
        }else{
            s[i]=b;
            s[i+1]=pr[pr[b][a]][invs[b]];
        }
    }
    return s;
}
int evaluate(const State& a,const vector<int>& w){
    int h=0;
    for(int z:w){
        int b=a[abs(z)-1];
        h=pr[z>0?b:invs[b]][h];
    }
    return h;
}

vector<int> getvec(){
    int j; cin>>j;
    vector<int> w(j);
    for(auto &a:w) cin>>a;
    return w;
}

int main(){
    int r,m,c;
    cin>>r>>m>>c;
    for(auto &a:pr) for(int &b:a) cin>>b;
    for(int &i:invs) cin>>i;
    for(int &i:tr) cin>>i;
    for(int &i:cls) cin>>i;
    for(int i=0;i<c;i++) gen.push_back(getvec());
    u=getvec(); v=getvec();
    assert(cin);
    vector<bool> seen(count3);
    vector<int> pending;
    map<Signature,pair<int,int>> hist;
    int orbits=0, maximum=0;
    for(int k=0;k<count3;k++) if(!seen[k]){
        ++orbits;
        pending.clear();
        pending.push_back(k);
        seen[k]=true;
        Signature key={0,3,3,3};
        for(size_t j=0;j<pending.size();j++){
            auto a=triple(pending[j]);
            for(const auto& g:gen){
                int y=id(moveby(a,g));
                if(!seen[y]){ seen[y]=true; pending.push_back(y); }
            }
            int b=evaluate(a,u), d=evaluate(a,v);
            for(int i=1;i<=3;i++){
                int level=tr[b]!=tr[d]?3:cls[b]!=cls[d]?2:b!=d;
                key[i]=min(key[i],level);
                b=pr[b][b]; d=pr[d][d];
            }
        }
        maximum=max(maximum,int(pending.size()));
        for(int p:pending){
            auto a=triple(p);
            key[0]=(a[1]!=r)+2*(a[2]!=m)+4*(a[3]!=0);
            auto it=hist.emplace(key,make_pair(0,p)).first;
            ++it->second.first;
            it->second.second=min(it->second.second,p);
        }
    }
    cout<<orbits<<' '<<maximum<<'\n';
    for(auto &t:hist){
        for(int v:t.first) cout<<v<<' ';
        cout<<t.second.first<<' ';
        auto a=triple(t.second.second);
        cout<<a[1]<<' '<<a[2]<<' '<<a[3]<<'\n';
    }
}
