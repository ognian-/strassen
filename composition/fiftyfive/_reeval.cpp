// Refine a finite exterior response partition. Output the answer class of
// each history whenever the old partition actually splits on a query.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Env=array<int,26>;
using Row=array<int64_t,14>;
Row read14(const Env&v){
 auto [a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p,q,r,s,t,u,w1,w,x,y,z]=v;
 auto sq=[](int64_t x){return x*x;};
 return {
   w*z+h+j-q,
   (g*k+2*g+k+1)*(h+j)+h-z,
   16*sq(k+1)*(k+1)*(k+2)*sq(n+1)+1-sq(f),
   2*n+p+q+z-e,
   sq(e)*e*(e+2)*sq(a+1)+1-sq(o),
   (sq(a)-1)*sq(y)+1-sq(x),
   16*sq(r)*sq(sq(y))*(sq(a)-1)+1-sq(u),
   n+l+w1-y,
   (sq(a)-1)*sq(l)+1-sq(m),
   a*i+k+1-l-i,
   (sq(a+sq(u)*(sq(u)-a))-1)*sq(n+4*d*y)+1-sq(x+c*u),
   p+l*(a-n-1)+b*(2*a*n+2*a-n*n-2*n-2)-m,
   q+y*(a-p-1)+s*(2*a*p+2*a-p*p-2*p-2)-x,
   z+p*l*(a-p)+t*(2*a*p-p*p-1)-p*m
 };
}
void emit(int v){cout.write(reinterpret_cast<char*>(&v),sizeof(v));}
template<class T> struct Classes{
 int n,count=1;
 vector<int> col,who;
 vector<T> value;
 Classes(int n):n(n),col(n,0),who(n,0),value(n){}
 void refine(int word,int mode){
    if(count==n)return;
    int i=0;
    while(i<n&&value[i]==value[who[col[i]]])i++;
    if(i==n)return;
    vector<int> p(n),v(n);
    iota(p.begin(),p.end(),0);
    sort(p.begin(),p.end(),[&](int i,int j){
        return col[i]!=col[j]?col[i]<col[j]:value[i]<value[j];});
    count=1;
    for(int j=0;j<n;j++){
        if(j&&(col[p[j]]!=col[p[j-1]]||value[p[j]]!=value[p[j-1]]))count++;
        v[p[j]]=count-1;who[count-1]=p[j];
    }
    col.swap(v);
    emit(word);emit(mode);emit(count);
    cout.write(reinterpret_cast<char*>(col.data()),n*sizeof(int));
 }
};
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 int n,m;cin>>n>>m;
 assert(sizeof(int)==4&&n==10368);
 vector<Env> X(n);
 for(auto &v:X)for(int &t:v)cin>>t;
 Classes<int> mask(n),sign(n);Classes<Row> exact(n);
 for(int j=0;j<m;j++){
    int h;cin>>h;
    array<int,3> a{},d{};
    for(int k=0;k<h;k++)cin>>a[k]>>d[k];
    for(int i=0;i<n;i++){
        Env v=X[i];bool ok=true;
        for(int k=0;k<h;k++){v[a[k]]+=d[k];ok &= v[a[k]]>=0;}
        if(!ok){mask.value[i]=-1;sign.value[i]=-1;exact.value[i].fill(INT64_MIN);continue;}
        Row z=read14(v);
        if(h<=1)exact.value[i]=z;
        int b=0,t=0;
        for(auto x:z){b=2*b+(x!=0); t=3*t+1+(x>0)-(x<0);}
        mask.value[i]=b;sign.value[i]=t;
    }
    mask.refine(j,0);sign.refine(j,1);
    if(h<=1)exact.refine(j,2);else assert(exact.count==n);
 }
 assert(cin);
}
