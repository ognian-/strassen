// Exhaust seven physical supplements to one signed installation.
// The first two chosen supplements are the first two dimension addresses.
#include <bit>
#include <cstdint>
#include <iostream>
#include <array>
#include <cassert>
#include <algorithm>
using U = uint64_t;
constexpr int N=838, D=68, W=(N+63)/64;
using Vec=std::array<U,W>;
using Part=std::array<U,32>;
constexpr U one=1;
int width[2];
U row[2][N], cap[5]={}, total[8]={};
Vec separated[2][38][38];
int choice[7];

inline int take(U &g){
  int i=std::countr_zero(g);
  g&=g-1;
  return i;
}

// Restrict candidates to those cutting B into parts of size at most two.
// 3 points must separate somewhere. With 4 points require two against two.
struct Rule {const U *x,*y,*z;};
inline Rule rule(int t,U g){
  int i=take(g), j=take(g), k=take(g);
  return {separated[t][i][j].data(),separated[t][i][k].data(),
          g?separated[t][i][take(g)].data():nullptr};
}
inline int extend(const Rule *rules,int count,int begin,int *out){
  int num=0;
  for(int w=begin/64;w<W;w++){
    U ok=~U(0);
    if(w==begin/64) ok<<=begin%64;
    if(w==W-1)ok&=(one<<(N%64))-1;
    for(int q=0;q<count && ok;q++){
      const auto &r=rules[q];
      U x=r.x[w], y=r.y[w];
      ok&=x|y;
      if(r.z)ok&=~(x^y^r.z[w]);
    }
    while(ok)out[num++]=64*w+take(ok);
  }
  return num;
}

void last(const Part (&p)[2],const int *pool,int size){
  int c[2][38]={};
  for(int t=0;t<2;t++)for(int j=0;j<16;j++){
    U g=p[t][j];
    while(g)c[t][take(g)]=2*j;
  }
  for(int a=0;a+2<size;a++){
    int i=pool[a]; choice[4]=i;
    U bucket[2][32]={};
    for(int t=0;t<2;t++)for(int j=0;j<16;j++){
      bucket[t][2*j]=p[t][j]&~row[t][i];
      bucket[t][2*j+1]=p[t][j]&row[t][i];
    }
    int good[N],ng=0;
    for(int b=a+1;b<size;b++){
      int j=pool[b]; bool valid=true;
      for(int t=0;t<2 && valid;t++)for(int u=0;u<32;u++){
        U g=bucket[t][u];
        if((g&(g-1)) && (!(row[t][j]&g)||!(~row[t][j]&g))){
          valid=false; break;
        }
      }
      if(valid)good[ng++]=j;
    }
    if(ng<2)continue;
    ++total[5];
    for(int b=0;b<ng;b++)for(int d=b+1;d<ng;d++){
      ++total[6];
      int j=choice[5]=good[b],h=choice[6]=good[d];
      bool valid=true;
      for(int t=0;t<2 && valid;t++){
        bool used[128]={};
        for(int x=0;x<width[t] && valid;x++){
          int id=c[t][x]+((row[t][i]>>x)&1)+2*16*((row[t][j]>>x)&1)+4*16*((row[t][h]>>x)&1);
          assert(id<128);
          if(used[id])valid=false;
          for(int r=1;r<128;r*=2)if(used[id^r])valid=false;
          used[id]=true;
        }
      }
      if(valid){
        ++total[7]; std::cout<<"match";
        for(int v:choice)std::cout<<" "<<v;
        std::cout<<"\n";
      }
    }
  }
}

inline void fourth(const Part (&p)[2], int begin){
  for(int j=begin;j<N-3;j++){
    ++total[3];
    Part split[2];Rule rules[32];int count=0;
    for(int t=0;t<2;t++)for(int k=0;k<8;k++){
      U g=p[t][k], u=g&row[t][j], v=g^u;
      int a=std::popcount(u),b=std::popcount(v);
      if(a>4 || b>4)goto bad;
      if(a>=3)rules[count++]=rule(t,u);
      if(b>=3)rules[count++]=rule(t,v);
      split[t][2*k]=u;split[t][2*k+1]=v;
    }
    {
      ++total[4];choice[3]=j;
      int pool[N],n=extend(rules,count,j+1,pool);
      if(n>=3)last(split,pool,n);
    }
    bad:;
  }
}

void search(const Part (&p)[2],int k,int begin){
  int end=k<2?D-(1-k):N-4;
  for(int j=begin;j<end;j++){
    Part split[2];
    for(int t=0;t<2;t++)for(int a=0;a<(1<<k);a++){
      U g=p[t][a], u=g&row[t][j],v=g^u;
      if(std::popcount(u)>cap[k] || std::popcount(v)>cap[k])goto bad;
      split[t][2*a]=u;split[t][2*a+1]=v;
    }
    ++total[k];choice[k]=j;
    if(k==2)fourth(split,j+1);
    else search(split,k+1,j+1);
    bad:;
  }
}

int main(int argc,char** argv){
  std::cin>>width[0]>>width[1];assert(width[0]+width[1]==72);
  for(int j=0;j<N;j++)for(int t=0;t<2;t++){
    std::cin>>row[t][j];
    for(int x=0;x<width[t];x++)for(int y=0;y<width[t];y++)
      separated[t][x][y][j/64]|=(((row[t][j]>>x)^(row[t][j]>>y))&1)<<(j%64);
  }
  assert(std::cin);
  for(int i=0;i<3;i++)cap[i]=32>>i;
  Part root[2]={};
  for(int t=0;t<2;t++)root[t][0]=(one<<width[t])-1;
  if(argc==1) search(root,0,0);
  else{
    int i=std::stoi(argv[1]);
    choice[0]=i;
    Part split[2]={};
    for(int t=0;t<2;t++){
      split[t][0]=row[t][i];
      split[t][1]=root[t][0]^row[t][i];
      if(std::popcount(split[t][0])>32||std::popcount(split[t][1])>32)return 1;
    }
    total[0]=1;
    search(split,1,i+1);
  }
  std::cout<<"stages";
  for(U x:total)std::cout<<" "<<x;
  std::cout<<"\n";
}
