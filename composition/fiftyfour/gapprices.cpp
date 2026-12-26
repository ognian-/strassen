// Paid contacts in a cubic graph. Costs are charged on dropping a still
// pending name, once per break between successive contacts of that name.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>

using Mask = unsigned;
int n, k;
Mask full;
std::array<std::array<Mask,3>,16> left;
std::array<Mask,65536> active;
struct Move { Mask vertex,early,late; int flag; };
struct Option { int score, loss; Mask next,avail,keep; Move move; };
std::vector<Move> moves;
std::vector<Option> answer;
std::unordered_map<unsigned,int> failed;
long long calls;
int size(Mask a){return __builtin_popcount(a);}

bool feasible(Mask rest, Mask ready, int budget){
    if(!rest)return true;
    unsigned key=(rest<<16)|ready;
    auto memo=failed.find(key);
    if(memo!=failed.end() && memo->second>=budget)return false;
    ++calls;
    // At most k+4 available bits before choosing k. Late wins ties.
    static std::array<Option,64*210> levels[17];
    auto& actions=levels[size(rest)];
    int count=0;
    for(const auto& a:moves)if(a.vertex&rest){
        Mask next=rest^a.vertex;
        Mask live=(ready|a.early)&(active[next]|a.late);
        int loss=std::max(0,size(live)-k);
        if(loss>budget)continue;
        // A live right meeting a late edge in this block earns a saving
        // immediately. A different live right can earn at most one instead.
        Mask forced=live&a.late;
        Mask extra=live&~forced;
        int need=std::max(0,k-size(forced));
        if(need>size(extra))need=size(extra);
        while(size(forced)>k)forced&=forced-1;
        auto emit=[&](Mask take){
            Mask v=(take|a.late)&active[next];
            assert(count<int(actions.size()));
            actions[count++]={loss*16+size(v),loss,next,v,take|forced,a};
        };
        if(!need)emit(0);
        else if(need==size(extra))emit(extra);
        else for(Mask z=extra;z;z=(z-1)&extra)if(size(z)==need)emit(z);
    }
    std::sort(actions.begin(),actions.begin()+count,[](const auto& a,const auto& b){
        return std::array<unsigned,4>{unsigned(a.score),a.next,a.avail,unsigned(a.move.flag)}
             < std::array<unsigned,4>{unsigned(b.score),b.next,b.avail,unsigned(b.move.flag)};
    });
    for(int i=0;i<count;i++){
        const auto& a=actions[i];
        if(i && actions[i-1].score==a.score && actions[i-1].next==a.next && actions[i-1].avail==a.avail)continue;
        if(feasible(a.next,a.avail,budget-a.loss)){
            answer.push_back(a);return true;
        }
    }
    failed[key]=budget;
    return false;
}

int main(){
    std::cin>>n;
    assert(n>=3 && n<=16);
    full=(1U<<n)-1;
    for(int i=0;i<n;i++){
        Mask row=0;
        for(auto& m:left[i]){
            int j;std::cin>>j;
            assert(j>=0 && j<n);
            m=1U<<j;row|=m;
        }
        assert(size(row)==3);
        for(int p=0;p<4;p++){
            Mask e=left[i][1+(p&1)]|((p&2)?left[i][0]:0);
            moves.push_back({1U<<i,e,row^e,p});
        }
    }
    for(Mask x=1;x<=full;x++){
        auto t=moves[4*__builtin_ctz(x)];
        active[x]=active[x&(x-1)]|t.early|t.late;
    }
    while(std::cin>>k){
        assert(k>=0 && k<=6);
        failed.clear();answer.clear();
        for(int budget=0;;budget++){
            calls=0;
            bool ok=feasible(full,0,budget);
            std::cout<<k<<" "<<budget<<" "<<calls<<" "<<failed.size()<<" "<<ok;
            if(ok){
                assert(int(answer.size())==n);
                for(auto it=answer.rbegin();it!=answer.rend();it++)
                    std::cout<<" "<<__builtin_ctz(it->move.vertex)<<" "<<it->move.flag<<" "<<it->keep<<" "<<it->loss;
            }
            std::cout<<std::endl;
            if(ok)break;
        }
    }
}
