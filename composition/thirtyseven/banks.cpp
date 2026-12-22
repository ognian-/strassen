// Enumerate price layers once and separate by genuine dual directions.
#include <iostream>
#include <vector>
#include <array>
#include <bit>
using namespace std;
using Z=unsigned long long;
int n,f,L,H; vector<int> cost,ids;
vector<Z> cuts;
array<long long, 4> count_[64];
int first[64];
void visit(int i,int r,int price,Z mask){
 if(!r){
    if(price<L)return;
    auto &v=count_[price-L];v[0]++;
    int j=0;
    for(auto h:cuts){
        if(j==8)v[1]++;
        if(popcount(mask&h)<3){
          if(!first[price-L]){first[price-L]=1;cout<<"c "<<price<<" "<<mask<<" "<<j<<endl;}
          return;
        }
        j++;
    }
    v[2]++;
    cout<<"t "<<price<<" "<<mask<<" 0\n";
    return;
 }
 for(int j=i;j<=n-r;++j){
    if(price+cost[j]*r>H)break;
    visit(j+1,r-1,price+cost[j],mask|(Z(1)<<j));
 }
}
int main(){
 cin>>n>>f>>L>>H;
 cost.resize(n);for(int &x:cost)cin>>x;
 cuts.resize(f);for(Z& x:cuts)cin>>x;
 visit(0,10,0,0);
 for(int j=L;j<=H;j++)cout<<"z "<<j<<" "<<count_[j-L][0]<<" "<<count_[j-L][1]<<" "<<count_[j-L][2]<<endl;
}
