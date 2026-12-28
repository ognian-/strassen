// One bit for each set of at most two waived actions. The final question
// has a direct test, including all clients that have already spent a lie.
#include "../fiftyfour/questions.hpp"

using Mask = __uint128_t;

template<int C>
struct Deadline {
    using B = Bits<C>;
    B all, yes[32], allow[16], forced;
    unsigned reply[64*C];
    int group[64*C]{};
    int n, m, l;
    vector<int> combinations;
    Mask whole=0, waivers[1<<14]{};

    struct State {
        B x,u;
        bool operator==(const State&) const=default;
    };
    struct Slot {
        Mask won;
        State key;
        int time;
    };
    int width;
    vector<Slot> data;
    struct Hash {
        uint64_t operator()(const State &s) const {
            uint64_t h=0;
            for(auto v:s.x.a) h=(h^(v+(h>>30)))*0x9e3779b97f4a7c15ull;
            for(auto v:s.u.a) h=(h^(v+(h>>30)))*0x9e3779b97f4a7c15ull;
            return h;
        }
    };
    unordered_map<State,Mask,Hash> top[20];
    long long visits[20]{};

    Deadline(int count, int labels, int questions): n(count),m(questions),l(labels) {
        assert(l<=14 && n<=64*C && m<=29);
        cin>>width;
        assert(width>=12 && width<=20);
        data.resize(size_t(1)<<width);
        for(int i=0;i<n;++i) {
            unsigned mask;
            cin>>reply[i]>>mask;
            assert(mask && mask<(1u<<l));
            all.set(i);
            if(has_single_bit(mask)){
                forced.set(i);
                group[i]=mask;
            }
            for(int j=0;j<m;++j) if(reply[i]>>j&1) yes[j].set(i);
            for(int j=0;j<l;++j) if(mask>>j&1) allow[j].set(i);
        }
        for(unsigned j=0;j<(1u<<l);++j) if(popcount(j)<=2){
            Mask active=Mask(1)<<combinations.size();
            combinations.push_back(j);
            whole|=active;
            for(unsigned k=j;;k=(k-1)&j) {
                waivers[k]|=active;
                if(!k) break;
            }
        }
    }

    template<class F>
    void each(B b, F f) const {
        for(int j=0;j<C;++j)
            for(auto x=b.a[j];x;x&=x-1)
                f(64*j+countr_zero(x));
    }

    Mask one(State s) const {
        B f=s.u&forced;
        if(!f.any())return whole;
        int a=countr_zero(unsigned(group[f.first()]));
        if((s.u-allow[a]).any()){
            unsigned need=0;
            each(f,[&](int i){ need|=group[i]; });
            return waivers[need];
        }
        // Every forced truthful client needs a. Each incompatible
        // alternative in x must already have spent its lie.
        B bad=s.x-allow[a];
        if(!bad.any()) return whole;
        unsigned p=~0u,q=~0u;
        each(f,[&](int i){p&=reply[i];q&=~reply[i];});
        each(bad,[&](int i){p&=~reply[i];q&=reply[i];});
        return p|q ? whole : waivers[1<<a];
    }

    Mask solve(State s,int t) {
        ++visits[t];
        if(t==1) return one(s);
        auto [x,u]=s;
        B f=u&forced;
        if(!f.any())return whole;
        int a=countr_zero(unsigned(group[f.first()]));
        if(!(x-allow[a]).any())return whole;
        unsigned need=0;
        each(f,[&](int i){need|=group[i];});
        if(!t)return waivers[need];
        // At any last-question parent at most one nonwaived forced
        // action can still have an honest client.
        if(popcount(need)>(1<<(t-1))+2)return 0;

        // Losing collisions only cause recomputation. An exact match
        // on time and both full bitsets is required for a lookup.
        if(t>=4) {
            auto it=top[t].find(s);
            if(it!=top[t].end())return it->second;
        }
        uint64_t h=t;
        for(auto v:x.a) h=(h^(v+(h>>30)))*0x9e3779b97f4a7c15ull;
        for(auto v:u.a) h=(h^(v+(h>>30)))*0x9e3779b97f4a7c15ull;
        Slot &slot=data[h>>(64-width)];
        if(slot.time==t && slot.key==s) return slot.won;
        Mask win=waivers[need];
        for(int k=0;k<m && win!=whole;k++) {
            B y=x&yes[k],z=x-yes[k];
            if(!y.any() || !z.any()) continue;
            if((f&y).size()<(f&z).size())swap(y,z);
            Mask v=solve({y|u,y&u},t-1);
            if(v&~win) win|=v&solve({z|u,z&u},t-1);
        }
        if(t>=4)top[t].emplace(s,win);
        else slot={win,s,t};
        return win;
    }

    void witness(State s,int t,int i,vector<int> &path) {
        auto [x,u]=s;
        B f=u&forced;
        unsigned active=0;
        each(f,[&](int k){active|=group[k];});
        if(!(active&~combinations[i])){path.push_back(-1); return;}
        int j=countr_zero(active);
        if(!(x-allow[j]).any()){path.push_back(-2-j); return;}
        assert(t>0);
        for(int k=0;k<m;++k){
            B y=x&yes[k],z=x-yes[k];
            if(!y.any() || !z.any())continue;
            State a{y|u,y&u},b{z|u,z&u};
            // Consult the same first child as in solve. Demanding the
            // other child first could open entirely new portions of the tree.
            bool rev=(f&y).size()<(f&z).size();
            if((solve(rev?b:a,t-1)>>i&1) && (solve(rev?a:b,t-1)>>i&1)){
                path.push_back(k);
                witness(a,t-1,i,path);
                witness(b,t-1,i,path);
                return;
            }
        }
        assert(false);
    }

    void check(int t) {
        Mask result=solve({all,all},t);
        cout<<t<<" "<<popcount(uint64_t(result))+popcount(uint64_t(result>>64));
        for(unsigned j=0;j<combinations.size();++j)
            if(result>>j&1) cout<<" "<<combinations[j];
        cout<<endl;
        for(int i=1;i<=t;++i) cout<<visits[i]<<" ";
        cout<<endl;
        if(result) {
            unsigned i=0;
            while(!(result>>i&1))++i;
            vector<int> path;
            witness({all,all},t,i,path);
            for(auto k:path) cout<<k<<" ";
            cout<<endl;
        }
    }
};

int main() {
    int n,l,m,t;
    cin>>n>>l>>m;
    if(n<=256){
        Deadline<4> A(n,l,m);
        while(cin>>t)A.check(t);
    }else{
        Deadline<5> A(n,l,m);
        while(cin>>t)A.check(t);
    }
}
