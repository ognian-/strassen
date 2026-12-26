// Exact bounded paths through the 81 local products. Read all masks from stdin.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

using Mask = std::uint64_t;
struct Action { int index; Mask after; int score; };
std::vector<Mask> support(81);
std::array<Mask,3> mark;
std::array<int,4096> digit;
std::vector<bool> reached(244140625); // 5^12
std::vector<int> order;
int visited, height;
Mask future;

// Each private bit implies its common bit. The five triples have codes 0..4.
int encode(Mask x) {
    int v=0;
    for(int k=0;k<12;k+=4)
        v=625*v+digit[((x>>k)&15)|((x>>(k+8))&240)|((x>>(k+16))&3840)];
    return v;
}

bool search(Mask used) {
    int id=encode(used);
    if(reached[id])return false;
    reached[id]=true;
    ++visited;
    Mask one=future, two=0;
    std::array<Action,84> choices;
    int n=0;
    for(int i=0;i<int(support.size());i++)if(support[i]&~used) {
        Mask t=support[i];
        two|=t&one;
        one|=t;
        choices[n++]={i,t|used,0};
    }
    if(!n)return true;
    int j=0;
    for(int i=0;i<n;i++) {
        auto a=choices[i];
        Mask t=support[a.index];
        // At this cut the other newly contained products are still pending.
        int u=__builtin_popcountll(((one&~t)|two)&a.after);
        if(u<=height) {
            a.score=u*64-__builtin_popcountll(t);
            choices[j++]=a;
        }
    }
    std::sort(choices.begin(),choices.begin()+j,[](auto x,auto y) {
        return x.score<y.score || (x.score==y.score && x.index<y.index);
    });
    for(int i=0;i<j;i++)if(search(choices[i].after)) {
        order.push_back(choices[i].index);
        return true;
    }
    return false;
}

int main(int argc, char**) {
    for(auto& a:support) std::cin>>a;
    for(auto& a:mark) std::cin>>a;
    assert(std::cin);
    bool whole=argc>1;
    if(whole)support.insert(support.end(),mark.begin(),mark.end());
    auto valid=[](Mask x) {
        assert(!(x>>36));
        assert(!(((x>>12)|(x>>24)) & ~x & 4095));
    };
    for(auto a:support)valid(a);
    for(auto a:mark)valid(a);
    for(int i=0;i<4096;i++) {
        int x=0;
        for(int j=0;j<4;j++)x=5*x+((i>>j)&1)+((i>>(j+4))&1)+2*((i>>(j+8))&1);
        digit[i]=x;
    }
    for(int p=0;p<(whole?1:3);p++)for(int h=15+p;h<=16+p;h++) {
        Mask old=0;
        future=0;
        if(!whole)for(int i=0;i<3;i++)((p>>i)&1?old:future)|=mark[i];
        height=h;
        visited=0;
        order.clear();
        std::fill(reached.begin(),reached.end(),false);
        bool ok=search(old);
        assert(ok==(h==16+p));
        std::cout<<p<<" "<<h<<" "<<visited;
        for(auto i=order.rbegin();i!=order.rend();i++)std::cout<<" "<<*i;
        std::cout<<"\n";
    }
}
