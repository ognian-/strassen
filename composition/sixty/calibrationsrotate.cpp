// Same interval recurrence as LIX with exact 128-bit multiplicities.
#include <cstdint>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <string>
using namespace std;
using Count=unsigned __int128;
using Z=int64_t;
struct State { Z cost=INT64_MAX; Count count=0; string a,b; };
struct Prices {
 Z P[50][51]{};
 Z operator()(int i,int p,int j) const {return P[p][j]-P[p][i];}
};
Prices L,R;
State S[50][51][6];
string num(Count c) { return (c>=10 ? num(c/10):"")+char('0'+c%10); }
Count times(Count a,Count b) {
 Count ans;
 if (__builtin_mul_overflow(a,b,&ans)) abort();
 return ans;
}
bool post(State& s,Z z,Count count) {
 if (s.cost<z) return false;
 if (z==s.cost) {
   if (__builtin_add_overflow(count,s.count,&s.count)) abort();
   return false;
 }
 s.cost=z; s.count=count;
 return true;
}
void solve(int n) {
 for (int i=0;i<n;++i) {
   for(auto &t:S[i][i+1]) t=State{};
   for(int a:{0,4,5}) S[i][i+1][a]={0,1,"0","0"};
 }
 auto pair=[](const string& a,const string& b){return "1"+a+b;};
 constexpr int split[][3]={{0,0,0},{1,0,1},{0,1,1},{2,0,2},{0,2,2},{1,1,2},{3,0,3},{0,3,3},{4,4,4},{5,5,5}};
 constexpr int triple[][3]={{0,0,0},{1,0,0},{0,1,0},{0,0,1}};
 for(int d=2;d<=n;d++) for(int i=0,j=d;j<=n;i++,j++){
   auto &best=S[i][j];
   for(auto &t:best)t=State{};
   for(int p=i+1;p<j;p++) {
     for(auto &[a,b,k]:split) {
       auto &A=S[i][p][a], &B=S[p][j][b];
       if (!A.count || !B.count) continue;
       Z z=A.cost+B.cost+(k!=5?L(i,p,j):0)+(k!=4?R(i,p,j):0);
       if(post(best[k],z,times(A.count,B.count))) {
          best[k].a=pair(A.a,B.a);
          best[k].b=pair(A.b,B.b);
       }
     }
     for(int q=p+1;q<j;q++) {
        Z left[]={L(i,p,j)+L(p,q,j),L(i,q,j)+L(i,p,q)};
        Z right[]={R(i,p,j)+R(p,q,j),R(i,q,j)+R(i,p,q)};
        for(auto &[a,b,c]:triple) {
           int k=1+a+b+c;
           auto &A=S[i][p][a], &B=S[p][q][b],&C=S[q][j][c];
           if(!A.count||!B.count||!C.count)continue;
           Z m=A.cost+B.cost+C.cost;
           for(int h=0;h<2;h++) if(post(best[k],m+left[h]+right[1-h],times(A.count,times(B.count,C.count)))) {
              best[k].a=h ? pair(pair(A.a,B.a),C.a): pair(A.a,pair(B.a,C.a));
              best[k].b=h ? pair(A.b,pair(B.b,C.b)): pair(pair(A.b,B.b),C.b);
           }
        }

        for(int r=q+1;r<j;r++) {
           auto &A=S[i][p][0], &B=S[p][q][0], &C=S[q][r][0], &D=S[r][j][0];
           Z z=A.cost+B.cost+C.cost+D.cost;
           auto pentagon=[&](const Prices& U,Z* t) {
             Z a=U(i,p,q), b=U(p,q,r), c=U(q,r,j), l=U(i,r,j), h=U(i,p,j);
             t[0]=l+U(i,q,r)+a; t[1]=l+U(i,p,r)+b;
             t[2]=h+U(p,r,j)+b; t[3]=h+U(p,q,j)+c;
             t[4]=U(i,q,j)+a+c;
           };
           Z left[5],right[5];
           pentagon(L,left); pentagon(R,right);
           auto tree=[&](int k) {
             switch(k) {
               case 0:return pair(pair(pair(A.a,B.a),C.a),D.a);
               case 1:return pair(pair(A.a,pair(B.a,C.a)),D.a);
               case 2:return pair(A.a,pair(pair(B.a,C.a),D.a));
               case 3:return pair(A.a,pair(B.a,pair(C.a,D.a)));
               default:return pair(pair(A.a,B.a),pair(C.a,D.a));
             }
           };
           for(int u=0;u<5;u++)for(int t:{2,3}){
              int v=(u+t)%5;
              Z m=z+left[u]+right[v];
              if(m<=best[3].cost&&post(best[3],m,times(times(A.count,B.count),times(C.count,D.count)))) {
                 best[3].a=tree(u); best[3].b=tree(v);
              }
           }
        }
     }
   }
 }
 auto &last=S[0][n];
 for(int k=0;k<4;k++){
   auto &t=last[k];
   assert(t.count);
   cout<<t.cost<<" "<<num(t.count)<<" "<<t.a<<" "<<t.b<<"\n";
 }
 cout<<last[4].cost+last[5].cost<<" "<<num(times(last[4].count,last[5].count))<<" "<<last[4].a<<" "<<last[5].a<<"\n";
}
int main(){
 int n;
 while(cin>>n) {
   assert(n>5&&n<50);
   for(auto T:{&L,&R})for(int i=0;i<n;i++)for(int j=0;j<=n;j++){
     cin>>T->P[i][j];
     assert(cin&&T->P[i][j]>=0&&T->P[i][j]<=10000000000000LL);
   }
   solve(n);
 }
}
