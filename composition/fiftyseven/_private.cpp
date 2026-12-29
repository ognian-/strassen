// Simultaneous private unit columns for bounded signed relations.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Word = unsigned long long;
struct Set {
    Word v[7]{};
    void put(int j){ v[j/64] |= 1ull<<(j%64); }
    int pop() const {
        int n=0;
        for(auto q:v) n+=__builtin_popcountll(q);
        return n;
    }
    int first() const {
        for(int i=0;i<7;i++) if(v[i]) return 64*i+__builtin_ctzll(v[i]);
        return -1;
    }
    bool meet(const Set &b,Set &out)const{
        Word a=0;
        for(int i=0;i<7;i++)a |= (out.v[i]=v[i]&b.v[i]);
        return a;
    }
    Set operator|(const Set& b)const{
        Set r;
        for(int i=0;i<7;i++)r.v[i]=v[i]|b.v[i];
        return r;
    }
};
struct Pick{Set u,z;};
struct Score{
    long long seen=0;
    int top=-1;
    array<int,6> rows{},cols{};
};
vector<Pick> staff;
array<Score,7> logs;
Set avail[7][6];
array<int,6> path;
void scan(int dep,int start,const Set &vacant,const Set &done){
    Score &s=logs[dep];
    ++s.seen;
    int price=done.pop()-dep;
    if(price>s.top){
        s.top=price;
        s.rows=path;
        for(int j=0;j<dep;j++)s.cols[j]=avail[dep][j].first();
    }
    if(dep==6)return;
    for(int k=start;k<int(staff.size());k++){
        const Pick &p=staff[k];
        if(!p.u.meet(vacant,avail[dep+1][dep]))continue;
        int j=0;
        while(j<dep&&avail[dep][j].meet(p.z,avail[dep+1][j]))++j;
        if(j!=dep)continue;
        path[dep]=k;
        Set V;
        p.z.meet(vacant,V);
        scan(dep+1,k+1,V,done|p.u);
    }
}
int main(){
    int n,m;
    cin>>n>>m;
    assert(m<=448);
    Set all;
    for(int j=0;j<m;j++)all.put(j);
    staff.resize(n);
    for(auto &p:staff)for(int j=0;j<m;j++){
        int a;
        cin>>a;assert(cin);
        if(a==0)p.z.put(j);
        if(a==1)p.u.put(j);
    }
    scan(0,0,all,Set());
    for(int i=0;i<=6;i++){
        Score &s=logs[i];
        cout<<s.seen<<" "<<s.top;
        if(s.seen){
            for(int j=0;j<i;j++)cout<<" "<<s.rows[j];
            for(int j=0;j<i;j++)cout<<" "<<s.cols[j];
        }
        cout<<"\n";
    }
}
