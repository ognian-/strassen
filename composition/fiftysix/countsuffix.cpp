// LVI parity-conditioned suffix searches. The wide additions are from LV.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using U = __uint128_t;
using I = __int128_t;
struct Wide {
  I hi = 0;
  U lo = 0;
  auto operator<=>(const Wide &b) const = default;
  Wide operator+(Wide b) const { return {hi+b.hi+(lo+b.lo<lo),lo+b.lo}; }
  Wide operator-(Wide b) const { return {hi-b.hi-(lo<b.lo),lo-b.lo}; }
};
using L=int64_t;
struct Key {
  Wide x;
  I y;
  L z,w;
  Key operator+(Key a) const {return {x+a.x,y+a.y,z+a.z,w+a.w};}
  Key operator-(Key a) const {return {x-a.x,y-a.y,z-a.z,w-a.w};}
};
constexpr int N=240;
Key A[N],S[N];
using Row = std::array<L,4>;
Row scale[N];
inline Row norm(Key v, const Row &p) {
  L s=p[0], e=s>=128?L(v.x.hi>>(s-128)):s>=64?L((v.x.lo>>s)|(U(v.x.hi)<<(128-s))):L(v.x.lo>>s);
  return {e,L(v.y>>p[1]),v.z>>p[2],v.w>>p[3]};
}
struct Check {
  Row c;
  L high[2][N+1]{},eps=0;
  inline L eval(const Row &r) const {
    return r[0]*c[0]+r[1]*c[1]+r[2]*c[2]+r[3]*c[3];
  }
  void build(int i) {
    for(auto &x:c) {
      std::cin>>x;
      assert(std::abs(x)<=(1<<20));
      eps+=(i+1)*std::abs(x);
    }
    for(int p: {0,1}) {
      std::vector<L> v;
      for(int j=2-p;j<=i;j+=2){
        L w=eval(norm(A[j],scale[i]));
        high[p][0]-=w;
        v.push_back(w);
        v.push_back(w);
      }
      std::sort(v.rbegin(),v.rend());
      for(int j=0;j<int(v.size());++j)
        high[p][j+1]=high[p][j]+v[j];
    }
  }
  inline bool ok(const Row &r,int a,int b,int x,int y) const {
    auto u=eval(r);
    return u<=high[0][a+x]+high[1][b+y]+eps &&
        -u<=high[0][a-x]+high[1][b-y]+eps;
  }
};
constexpr int M=24;
Check bank[N][M];
int m;
L calls,filtered,passed;
inline Wide mag(Wide a) { return a.hi<0?Wide{}-a:a; }
inline I mag(I a) { return a<0?-a:a; }
bool visit(int i,Key v,int x,int y) {
  ++calls;
  auto &t=S[i];
  if(mag(v.x)>t.x || mag(v.y)>t.y || std::abs(v.z)>t.z || std::abs(v.w)>t.w)
    return false;
  int a=i/2,b=(i+1)/2;
  if (std::abs(x)>a || std::abs(y)>b) return false;
  if (i<89) return true;
  ++filtered;
  auto r=norm(v,scale[i]);
  for(int h=0;h<m;++h)if(!bank[i][h].ok(r,a,b,x,y))return false;
  ++passed;
  auto p=1-i%2,q=i%2;
  return visit(i-1,v-A[i],x-p,y-q)||visit(i-1,v+A[i],x+p,y+q)||visit(i-1,v,x,y);
}
int main(int argc,char **argv){
  assert(argc==3);
  int start=std::stoi(argv[1]),stop=std::stoi(argv[2]);
  std::cin>>m;
  assert(m<=M && stop<N);
  Wide C[90]{};C[0]={0,1};
  for(int i=1;i<=stop;++i) {
    for(int j=89;j>0;--j)C[j]=C[j]+C[j-1];
    A[i]={C[89],I(C[26].lo),L(C[9].lo),L(C[3].lo)};
    S[i]=S[i-1]+A[i];
    if(i<89)continue;
    for(auto &x:scale[i])std::cin>>x;
    for(int k=0;k<m;++k)bank[i][k].build(i);
    assert(std::cin.good());
    if(i<start)continue;
    calls=filtered=passed=0;
    if(visit(i-1,A[i],1-i%2,i%2))return 1;
    std::cout<<i<<" "<<calls<<" "<<filtered<<" "<<passed<<std::endl;
  }
}
