"""Minimum-length periodic parameter panels for triple-clipped rotations."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._write import emit

CPP = r"""
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
#include <cassert>
using namespace std;
constexpr int Q=1000000007,P=101,D=48;
using Word=array<int,D>;
using Map=array<unsigned char,D>;
using V=array<long long,D>;
using Table=array<Word,D>;
int n;
int rankmod(Table T){
  int row=0;
  for(int j=0;j<n;j++){
    int i=row;
    while(i<n&&T[i][j]%P==0)i++;
    if(i==n)continue;
    swap(T[row],T[i]);
    int a=T[row][j]%P;
    for(int k=row+1;k<n;k++){
      int b=T[k][j]%P;
      for(int l=j;l<n;l++)T[k][l]=(a*(T[k][l]%P)-b*(T[row][l]%P))%P;
    }
    row++;
  }
  return row;
}
int step(V&x,int f,Map&prev){
  int m=0;
  // A rank enters only its own integer cell or the next, hence a
  // backward scan can only join one of the last two cells.
  V keys{},sums{};
  Word counts{},index{};
  for(int i=0;i<n;i++){
    long long t=x[i]+f*(1+(i%3==0)),k=t/Q;
    if(t%Q==0)return -1;
    int j=m;
    while(j&&keys[j-1]>k)j--;
    if(j&&keys[j-1]==k)j--;
    else {
      if(j<m){
        keys[m]=keys[m-1];counts[m]=counts[m-1];sums[m]=sums[m-1];
        for(int p=i-1;p>=0&&index[p]>=j;p--)index[p]++;
        // Earlier positions may also have reached this group.
        for(int p=0;p<i;p++)if(index[p]==j)index[p]++;
        assert(j==m-1);
      }
      keys[j]=k;counts[j]=0;sums[j]=0;m++;
    }
    counts[j]++;sums[j]+=t%Q;index[i]=j;
  }
  Word central{};
  int p=0;
  for(int i=0;i<m;i++){
    if(sums[i]%Q==0)return -1;
    int high=sums[i]/Q;
    for(int j=0;j<counts[i]-high-1;j++)x[p++]=keys[i]*Q;
    central[i]=p;x[p++]=keys[i]*Q+sums[i]%Q;
    for(int j=0;j<high;j++)x[p++]=(keys[i]+1)*Q;
  }
  for(int i=0;i<n;i++)prev[i]=central[index[i]];
  return m;
}
int main(){
  uint32_t seed=63711;
  for(int q=2;q<=15;q++){
    n=3*q; int r=n-2*q/3;
    int best=0,cost=0,steps=0;
    for(int trial=0;trial<4&&best<r;trial++){
      Word F{};
      for(int j=0;j<r;j++){
        seed=1664525u*seed+1013904223u;
        F[j]=Q/64+seed%(Q/32);
      }
      V x{};
      int cap=12000+(q>=9)*44000+(q>=12)*71000;
      vector<Map> path(cap);
      for(int j=0;j<cap;j++){
        int m=step(x,F[j%r],path[j]);steps++;
        if(m<0)break;
        if(m<r)continue;
        if(++cost>80)break;
        Table R{},U{};
        Map B{};
        for(int k=0;k<n;k++)B[k]=k;
        for(int h=j;h>=0;h--){
          for(int k=0;k<n;k++){
            R[h%r][B[path[h][k]]]+=1+(k%3==0);
          }
          Map C=B; for(int k=0;k<n;k++)B[k]=C[path[h][k]];
          if(all_of(B.begin()+1,B.begin()+n,[&](int i){return i==B[0];})){
            for(int i=0;i<r;i++)R[i][B[0]]+=4*q*((h+r-1-i)/r);
            break;
          }
        }
        int rank=rankmod(R);
        best=max(best,rank);
        if(rank<r)continue;
        Map A{};
        V y=x;
        assert(step(y,1,A)>0);
        for(int i=0;i<r;i++)
          for(int k=0;k<n;k++){
            if(x[k]%Q)assert(A[k]==k);
            U[i][A[k]]+=R[i][k];
          }
        assert(rankmod(U)==r);
        cout<<q<<" "<<trial<<" "<<r<<" "<<j+1<<" "<<steps<<" "<<cost;
        for(int k=0;k<r;k++)cout<<" "<<F[k];
        for(int k=0;k<n;k++)cout<<" "<<x[k];
        for(int i=0;i<r;i++)for(int k=0;k<n;k++)cout<<" "<<R[i][k];
        cout<<endl;break;
      }
    }
    if(best<r)cout<<q<<" -1 "<<r<<" "<<best<<" "<<steps<<" "<<cost<<endl;
  }
}
"""


def run():
    with TemporaryDirectory() as d:
        path = Path(d) / "period"
        check_output(
            ["g++", "-x", "c++", "-std=c++20", "-O3", "-", "-o", str(path)],
            input=CPP,
            text=True,
        )
        s = check_output([str(path)], text=True)
    data = []
    for line in s.splitlines():
        q, seed, r, n, steps, cost, *z = map(int, line.split())
        print(q, seed, r, n, steps, cost, flush=True)
        item = [q, seed, r, n, steps, cost]
        if z:
            w = z[:r]
            x = z[r : r + 3 * q]
            raw = z[r + 3 * q :]
            assert len(raw) == 3 * q * r
            cols = [raw[3 * q * i : 3 * q * (i + 1)] for i in range(r)]
            assert [sum(c) for c in cols] == [
                4 * q * ((n + r - 1 - i) // r) for i in range(r)
            ]
            assert x == [
                sum(f * u for f, u in zip(w, c)) % 1000000007
                + x[i] // 1000000007 * 1000000007
                for i, c in enumerate(zip(*cols))
            ]
            item.extend([w, x, cols])
        data.append(item)
    return data


if __name__ == "__main__":
    emit(run)
