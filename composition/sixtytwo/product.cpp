// A candidate term and an arithmetic orbit have to occur simultaneously.
// Input: exponent vectors on a single character, then the 144 full orbits.
#include <bitset>
#include <cassert>
#include <iostream>
#include <array>
#include <vector>
#include <unordered_map>
using namespace std;

using Word = array<unsigned,6>;
constexpr int M = 144;
struct Entry {int term, orbit;};

int main(){
    int n;
    cin >> n;
    vector<Word> terms(n);
    auto read=[](Word& a){for(auto& x:a) cin >> x;};
    for(auto& a:terms) read(a);
    vector<Word> labels(20*M);
    for(auto& a:labels) read(a);
    assert(cin);
    unordered_map<unsigned,vector<Entry>> equations;
    for(int t=0;t<n;t++)for(int l=0;l<int(labels.size());l++){
        unsigned id=0;
        bool in=true;
        for(int i=0;i<6;i++){
            unsigned s=terms[t][i]+labels[l][i];
            if(s>32){in=false;break;}
            id=(id<<5)+(s-1);
        }
        if(in) equations[id].push_back({t,l/20});
    }
    vector<bitset<M>> possible(n);
    for(auto& a:possible) a.set();
    cout<<n<<" "<<equations.size();
    // Synchronous rounds so the reported history is independent of hash order.
    int count=n*M;
    cout<<" "<<count;
    while(count){
        auto next=possible;
        for(const auto& [z,row]:equations) for(auto [t,i]:row){
            if(!next[t][i]) continue;
            bool partner=false;
            for(auto [u,j]:row)
                if(t!=u && possible[u][j] && possible[t][j] && possible[u][i]){
                    partner=true;
                    break;
                }
            if(!partner)next[t].reset(i);
        }
        int left=0;
        for(auto& a:next)left+=a.count();
        if(count==left)break;
        possible.swap(next);
        count=left;
        cout<<" "<<count;
    }
    cout<<endl;
}
