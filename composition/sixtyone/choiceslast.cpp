// One remaining negative branch of the old game at edit budget four.
#define main archived_edits
#include "../sixty/choicesedits.cpp"
#undef main

int main(){
    int m,n,P,t;
    cin>>m>>n>>P>>t;
    assert(m==280&&n==6&&t==10);
    B all;
    reject.resize(n);
    forced.resize(n);
    for(int h=0;h<m;h++){
        int b,x;
        cin>>b>>x;
        all.set(h);
        for(int i=0;i<28;i++)yes[i].set(h,(x>>i)&1);
        for(int i=0;i<n;i++){
            reject[i].set(h,!((b>>i)&1));
            forced[i].set(h,b==(1<<i));
        }
    }
    tree.resize(P);
    for(auto& row:tree)for(auto& x:row)cin>>x;
    limit=10000000;
    auto [a,l,r]=tree.at(0);
    int edits=4-(a!=27);
    B u=all & ~yes[27];
    bool answer=go(all,u,l,t-1,edits);
    cout<<edits<<" "<<u.count()<<" "<<visits<<" "<<checks<<" "<<answer<<endl;
}
