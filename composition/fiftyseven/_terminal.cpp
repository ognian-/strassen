// The same terminal orientation enumerator as in LV. All costs through 12.
#define main archived_six_search
#include "../fiftyfive/_sixanswers.cpp"
#undef main
#include <numeric>
namespace {
long long genuine,needcalendar;
int bound;

void record_ticket(){
  ++binary;
  Gaps gaps=needs[rows[0]];
  for(int i=1;i<6;i++)for(int j=0;j<7;j++) gaps[j]&=needs[rows[i]][j];
  int fee=0;
  for(int i=0;i<7;i++)for(auto c=gaps[i];c;c&=c-1){
    int j=64*i+countr_zero(c);
    int h=0;
    for(int q:rows){
      h=gcd(h,table[q][j]);
      if(h==1)break;
    }
    if(h!=1)return;
    ++fee;
  }
  ++genuine;
  unsigned parts=~0u;
  for(int i=0;i<6 && parts;i++)
    for(int j=0;j<i && parts;j++)
      for(int k=0;k<j && parts;k++)
        if(!triple(site[rows[i]],site[rows[j]],site[rows[k]]))
          parts&=valid[(1<<i)|(1<<j)|(1<<k)];
  needcalendar+=bool(parts);
  int cost=200;
  for(auto bits=parts;bits;bits&=bits-1){
    int part=countr_zero(bits);
    auto a=placements(part,bound);
    if(a.options.empty())continue;
    auto b=placements(63^part,bound);
    if(b.options.empty())continue;
    for(auto &x:a.options)for(auto &y:b.options)
      cost=min({cost,x.follow(y),y.follow(x)});
  }
  if(cost<=bound){
    cout<<"choice "<<cost<<" "<<fee;
    for(int i:rows)cout<<" "<<i;
    cout<<"\n";
    ++allocated;
  }
}

// Partition by the first chosen mask covering the rarest missing coordinate.
void scan(int t,const Gaps &gaps,Set allowed){
  ++visits[t];
  int x=0;
  while(x<7&&!gaps[x])x++;
  int j=x==7?-1:x*64+countr_zero(gaps[x]);
  if(t==1){
    for(int h=0;h<27;h++){
      auto a=allowed[h];
      if(j>=0){
        for(int i=x;i<7 && a;i++)
          for(auto z=gaps[i];z&&a;z&=z-1)
            a&=odd_suppliers[i*64+countr_zero(z)][h];
      }
      for(;a;a&=a-1){
        rows[0]=h*64+countr_zero(a);
        record_ticket();
      }
    }
    return;
  }
  for(int h=0;h<27;h++){
    auto z=j<0?allowed[h]:allowed[h]&odd_suppliers[j][h];
    for(;z;z&=z-1){
      int k=h*64+countr_zero(z);
      allowed[h]&=~(1ull<<(k%64));
      rows[t-1]=k;
      Gaps left;
      for(int i=0;i<7;i++)left[i]=gaps[i]&~odd[k][i];
      scan(t-1,left,allowed);
    }
  }
}
}

int main(){
  cin>>bound;
  for(unsigned t=0;t<64;t++)
    for(unsigned s=0;s<32;s++)
      if((s&t)!=t && (s&t))valid[t]|=1u<<s;
  Set all{};
  Gaps goals{};
  int total=0;
  for(int j=0;j<D;j++)goals[j/64]|=1ull<<(j%64);
  for(int k=0;k<N;k++){
    cin>>site[k];
    assert(popcount(unsigned(site[k]))==7);
    rows[0]=k;
    bool possible=!placements(1,bound).options.empty();
    if(possible){
      ++total;
      all[k/64]|=1ull<<(k%64);
    }
    for(int j=0;j<D;j++){
      int a;cin>>a;
      assert(cin && a>=0 && a<1000);
      if(a%2){
        odd_suppliers[j][k/64]|=1ull<<(k%64);
        odd[k][j/64]|=1ull<<(j%64);
      }
      if(a!=1)needs[k][j/64]|=1ull<<(j%64);
      table[k][j]=a;
    }
  }
  cerr<<"reachable "<<total<<endl;
  scan(6,goals,all);
  cout<<"summary "<<total<<" "<<binary<<" "<<genuine<<" "<<needcalendar<<" "<<allocated;
  for(int i=1;i<=6;i++)cout<<" "<<visits[i];
  cout<<endl;
  return 0;
}
