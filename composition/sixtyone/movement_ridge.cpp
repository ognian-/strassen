// Outward primitives, projective coordinates and ten-arc checks adapted from LX movement_pascal.cpp.
// Closed dyadic sections of the formal graph, with actual width as a third
// unknown. Compile without fast-math and without floating point contraction.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <utility>
using namespace std;
static_assert(numeric_limits<double>::is_iec559);
double up(double x) { return nextafter(x, INFINITY); }
double down(double x) { return nextafter(x, -INFINITY); }
struct I {
  double l, h;
  I(double a = 0) : l(a), h(a) {}
  I(double a, double b) : l(a), h(b) { assert(a <= b); }
  double mag() const { return max(abs(l), abs(h)); }
  bool inside(I x) const { return x.l < l && h < x.h; }
};
I operator+(I x, I y) { return {down(x.l + y.l), up(x.h + y.h)}; }
I operator-(I x, I y) { return {down(x.l - y.h), up(x.h - y.l)}; }
I operator*(I x, I y) {
  double a = x.l * y.l, b = x.l * y.h, c = x.h * y.l, d = x.h * y.h;
  return {down(min({a, b, c, d})), up(max({a, b, c, d}))};
}
I operator/(I x, I y) {
  assert(y.h < 0 || y.l > 0);
  return x * I(down(1 / y.h), up(1 / y.l));
}
I radical(I x) {
  assert(x.l > 0);
  return {down(sqrt(x.l)), up(sqrt(x.h))};
}
double radical(double x) { return sqrt(x); }
struct D {
  I v;
  array<I, 4> d{};
  D(double a = 0) : v(a) {}
  D(I a, int j = -1) : v(a) {
    if (j >= 0)
      d[j] = 1;
  }
};
D operator+(D x, D y) {
  D r(x.v + y.v);
  for (int i = 0; i < 4; i++)
    r.d[i] = x.d[i] + y.d[i];
  return r;
}
D operator-(D x, D y) {
  D r(x.v - y.v);
  for (int i = 0; i < 4; i++)
    r.d[i] = x.d[i] - y.d[i];
  return r;
}
D operator*(D x, D y) {
  D r(x.v * y.v);
  for (int i = 0; i < 4; i++)
    r.d[i] = x.v * y.d[i] + x.d[i] * y.v;
  return r;
}
D operator/(D x, D y) {
  D r(x.v / y.v);
  for (int i = 0; i < 4; i++)
    r.d[i] = (x.d[i] - r.v * y.d[i]) / y.v;
  return r;
}
D radical(D x) {
  D r(radical(x.v));
  for (int i = 0; i < 4; i++)
    r.d[i] = x.d[i] / (2 * r.v);
  return r;
}
template <class T> T sq(T x) { return x * x; }
template <class T> struct Pt {
  T p, g;
  T beta() const { return sq(p) + g; }
  T f(T x) const { return p + g / (p - x); }
  T F(T x, T y) const { return (x - p) * (y - p) + g; }
};
template <class T> Pt<T> pt(T a, T b) {
  T s = a + b + 2, u = 1 + radical((2 * a + 1) / (2 * s));
  return {radical((2 * b + 1) / (2 * s)) / u, 1 / (s * sq(u))};
}
template <class T> struct Shape {
  Pt<T> Z, P, R, S, L, B;
  T x, t, c, v;
  Shape(T m, T n, T u, int mode) {
    T q = m + u;
    Z = pt(q + n + u, T(0));
    P = pt(m, n + u);
    R = pt(q + n, n);
    S = pt(q, n);
    B = pt(m + n + u, n + u);
    T h = (P.beta() - Z.beta()) / (P.p - Z.p), z = Z.p * h - Z.beta();
    c = (h + radical(sq(h) - 4 * z)) / 2;
    x = z / c;
    t = mode < 0 ? R.f(x) : x * (5 + 2 * radical(T(6)));
    v = (sq(3 * (1 - x * t) / (x + t)) - 1) / 2;
    L = pt(mode == 0 ? v : (mode==3 ? q : m), T(0));
    if (mode > 0)
      t = L.f(x);
  }
};
I span(double a, double d) { return I(a) + I(-d, d); }
array<double, 8> geometry(I Y, I v, I u, int mode) {
  int k=2;
  I q = Y + u;
  auto W = Shape<I>(Y, v, u, mode);
  auto Z = W.Z, P = W.P, R = W.R, S = W.S, L = W.L, B = W.B;
  auto l = L.p, z = Z.p, p = P.p, r = R.p, s = S.p, xx = W.x, t = W.t, c = W.c;
  I lo = S.f(p), hi = R.f(z), cut = I(34) / 100;
  I d = (xx + t) / (1 - xx * t), e = (t + c) / (1 - t * c);
  auto ratio = [](I a, I b) { return radical((2 * b + 1) / (2 * a + 1)); };
  auto U = k == 2 ? B : S;
  array<double, 8> checks;
  checks.fill(1e10);
  auto guard = [&](int i, initializer_list<I> terms) {
    for (auto w : terms)
      checks[i] = min(checks[i], w.l);
  };
  guard(1, {xx, z - xx, c - p, 1 - c, t - l, l - z, s - r, p - s, r - z,
            B.p - t,S.p - t, c - U.p, lo - l, t - lo, hi - t, cut - hi, s - cut});
  guard(2, {lo * z - Z.beta(), p + hi * (p - 1) - P.beta(), P.F(l, B.p),P.F(l,S.p),
            Z.F(l, U.p), Z.F(l, s), Z.F(L.f(cut), S.f(cut))});
  guard(3, {d / 3 - ratio(Y + v, 0), e / 3 - ratio(Y, 0), pt(Y, I(0)).F(t, c),
            pt(Y + v, I(0)).F(xx, t), ratio(q + v, v) - d * (q + 1) / (q - 1),
            e / (1 + 2 / (2 * v + 1)) - ratio(Y + v + u, v + u),
            v + I(1) / 2 - sq((2 * q + 3) * e) / (2 * (2 * q + 1))});
  for (int a = 0; a < 2; a++)
    for (int i = 0; i < 2; i++)
      for (int b = 0; b < 2; b++)
        for (int j = 0; j < 2; j++) {
          int id = 8 * a + 4 * i + 2 * b + j;
          if (id != 3 && id != 14)
            guard(4,
                  {0 -
                   pt(Y + i * u + a * (v + b * u), j * (v + b * u)).F(xx, c)});
        }
  guard(5, {1 - xx * c -
            (xx + c) * ratio(Y, v + u) * (2 * Y + 3) / (2 * (v + u) + 1)});
  guard(6, {B.f(p)-lo, c-s, W.R.F(xx,t)});
  guard(7, {t-xx,c-t,S.p-B.p,1-xx*t,1-c*t});
  return checks;
}
struct C2 {
 double m,u;
};
template<class T> array<T,2> cost(T m,T n,T u,int mode){
 Shape<T> H(m,n,u,mode);
 return {H.S.F(H.t,H.c),H.B.F(H.t,H.c)};
}
C2 center(double n,int mode){
 double m=40.34-3.5*(n-37.8),u=5-.55*(n-37.8);
 for(int j=0;j<7;j++){
   auto [a,b]=cost(m,n,u,mode);
   double h=1e-5;
   auto [x,y]=cost(m+h,n,u,mode);
   auto [z,t]=cost(m,n,u+h,mode);
   x-=a;y-=b;z-=a;t-=b;
   double d=x*t-z*y;
   m-=h*(t*a-z*b)/d;u-=h*(x*b-y*a)/d;
 }
 return {m,u};
}
struct Outer {
 D f,m;
 Outer(double x=0): f(x),m(0) {}
 Outer(D a,D b):f(a),m(b) {}
};
Outer operator+(Outer x,Outer y){return {x.f+y.f,x.m+y.m};}
Outer operator-(Outer x,Outer y){return {x.f-y.f,x.m-y.m};}
Outer operator*(Outer x,Outer y){return {x.f*y.f,x.m*y.f+x.f*y.m};}
Outer operator/(Outer x,Outer y){D t=x.f/y.f;return {t,(x.m-t*y.m)/y.f};}
Outer radical(Outer x){D d=radical(x.f);return {d,x.m/(2*d)};}

struct Bridge{
 int l,r;
 C2 box;
};
array<Bridge,3> anchors;
constexpr double UNIT=0x1p-22;
constexpr int count_rates=14;
struct Piece {
 int mode,seen=0;
 double bounds[count_rates][2]{},maxcon=0,least=1;
 Piece(int k):mode(k) {
   for(auto &row:bounds){row[0]=1e10;row[1]=-1e10;}
 }
 double test(double n,double h,C2 r,double a,double b){
   D m(span(r.m,a),0),u(span(r.u,b),3),y(span(n,h),1);
   auto [f,g]=cost(m,y,u,mode);
   auto [v,w]=cost(I(r.m),I(n),I(r.u),mode);
   auto mid=[](I x){return (x.l+x.h)*.5;};
   double x=mid(f.d[0]),z=mid(f.d[3]),X=mid(g.d[0]),Z=mid(g.d[3]);
   double det=x*Z-X*z;
   auto risk=[&](I A,I B,int row){
      I e=I((A*v+B*w).mag()) + I((A*f.d[0]+B*g.d[0]-(row==0)).mag())*a +
       I((A*f.d[3]+B*g.d[3]-(row==1)).mag())*b+I((A*f.d[1]+B*g.d[1]).mag())*h;
      return (e/(row?b:a)).h;
   };
   return max(risk(Z/det,-z/det,0),risk(-X/det,x/det,1));
 }
 bool tile(double n,double h) {
   double a=5*h,b=h;
   C2 r=center(n,mode);
   double con=test(n,h,r,a,b);
   if(!(con<1))return false;
   for(double y:{n-h,n+h}){
     C2 t=center(y,mode);
     double rad=0x1p-22;
     if(!span(t.m,rad).inside(span(r.m,a))||!span(t.u,rad).inside(span(r.u,b)))return false;
     con=max(con,test(y,0,t,rad,rad));
     if(!(con<1))return false;
   }
   for(auto const&v:anchors) if(n+h>=v.l*UNIT&&n-h<=v.r*UNIT){
     assert(span(v.box.m,10*UNIT).inside(span(r.m,a)));
     assert(span(v.box.u,2*UNIT).inside(span(r.u,b)));
   }
   if(n-h<37.8&&37.8<n+h){
     assert(span(40.34347846,1e-7).inside(span(r.m,a)));
     assert(span(5.00273867,1e-7).inside(span(r.u,b)));
   }
   D m(span(r.m,a),0),u(span(r.u,b),3),N(span(n,h),1);
   Shape<D>T(m,N,u,mode);
   auto checks=geometry(m.v,N.v,u.v,mode);
   double margin=*min_element(checks.begin(),checks.end());
   if(margin<=0)return false;
   auto f=T.S.F(T.t,T.c),g=T.B.F(T.t,T.c);
   auto F=f.d,G=g.d;
   I det=F[0]*G[3]-F[3]*G[0];
   if(det.h>=0 || G[3].h>=0 || F[3].h>=0)return false;
   I dm=(F[3]*G[1]-F[1]*G[3])/det;
   I du=(G[0]*F[1]-F[0]*G[1])/det;
   auto path=[&](D x){return x.d[0]*dm+x.d[1]+x.d[3]*du;};
   auto c=T.c.v,x=T.x.v,z=T.Z.p.v,t=T.t.v,l=T.L.p.v;
   auto slope=[&](I p){return (l-x)/(t-l)*(c-z)+(c-p)/(p-t)*(x-z);};
   I ks=slope(T.S.p.v),kb=slope(T.B.p.v);
   I mix=(0-G[0])/(T.B.p.v-t)*ks+F[0]/(T.S.p.v-t)*kb;
   if(ks.l<=0||F[0].l<=0||dm.h>=0||du.h>=0||path(T.v-m).l<=0||path(T.v-m-u).l<=0)return false;
   if(kb.l<=0&&mix.l<=0)return false;
   // At the lower turn follow the directional derivative of the B equation.
   I curve(0),horizontal(0);
   if(n-h>=36.5&&n+h<=36.75){
     auto S=cost(Outer(m,1),Outer(N,0),Outer(u,0),mode)[1].m;
     curve=path(S);horizontal=S.d[0];
     if(curve.h>=0||horizontal.l<=0)return false;
   } else if(n+h<=36.5 ? G[0].l<=0 : G[0].h>=0)return false;
   I rates[]={dm,du,F[0],G[0],F[3],G[3],path(T.v-m),path(T.v-m-u),ks,kb,mix,curve,horizontal,T.t.v-T.R.p.v};
   for(int i=0;i<count_rates;++i){
     bounds[i][0]=min(bounds[i][0],rates[i].l);
     bounds[i][1]=max(bounds[i][1],rates[i].h);
   }
   ++seen;maxcon=max(maxcon,con);least=min(least,margin);
   return true;
 }
 void cover(double a,double b){
    double m=(a+b)*.5,h=(b-a)*.5;
    if(tile(m,h))return;
    if(h<0x1p-17){fprintf(stderr,"failed tile %.8f\n",m);exit(2);}
    cover(a,m);cover(m,b);
 }
 void show(){
   printf("%d %d %d %lld",mode,seen,int(ceil(up(maxcon*1e8))),(long long)floor(down(least*1e12)));
   for(auto &a:bounds)printf(" %lld %lld",(long long)floor(down(a[0]*1e12)),(long long)ceil(up(a[1]*1e12)));
   puts("");fflush(stdout);
 }
};
D event(double n,C2 t,int mode,double h,int j){
 D m(span(t.m,h),0),u(span(t.u,h),3),y(n);
 Shape<D> T(m,y,u,mode);
 if(!j)return D(0-T.B.F(T.t,T.c).d[0]);
 return j==1?T.v-m:T.v-m-u;
}
void isolate(){
 for(int j=0;j<3;j++){
   int mode=j==2?0:1;
   double lo=j==0?36.5:j==1?38:40.375;
   double hi=j==0?36.75:j==1?38.125:40.5;
   int l=int(lo/UNIT),r=int(hi/UNIT);
   while(l+1<r){
     int t=(l+r)/2;
     double n=t*UNIT;
     if(event(n,center(n,mode),mode,0,j).v.l<0)l=t;else r=t;
   }
   --l;++r;
   assert(l*UNIT>lo&&r*UNIT<hi);
   auto A=center(l*UNIT,mode),B=center(r*UNIT,mode);
   double h=0x1p-33;
   Piece p(mode);
   assert(p.test(l*UNIT,0,A,h,h)<1&&p.test(r*UNIT,0,B,h,h)<1);
   assert(event(l*UNIT,A,mode,h,j).v.h<0&&event(r*UNIT,B,mode,h,j).v.l>0);
   double n=(l+r)*UNIT/2;
   C2 t=center(n,mode);
   assert(p.test(n,1.5*UNIT,t,10*UNIT,2*UNIT)<1);
   assert(span(A.m,h).inside(span(t.m,10*UNIT))&&span(A.u,h).inside(span(t.u,2*UNIT)));
   assert(span(B.m,h).inside(span(t.m,10*UNIT))&&span(B.u,h).inside(span(t.u,2*UNIT)));
   anchors[j]={l,r,t};
   printf("a %d %d %d %d %d %d\n",l,r,int(floor(down((t.m-10*UNIT)*1e6))),
      int(ceil(up((t.m+10*UNIT)*1e6))),int(floor(down((t.u-2*UNIT)*1e6))),int(ceil(up((t.u+2*UNIT)*1e6))));
 }
}
int main(){
 isolate();
 for(auto row:{array<int,3>{1,288,292},{1,292,294},{1,294,305},{0,304,324},{3,323,326}}){
   Piece p(row[0]);
   for(int j=row[1];j<row[2];++j)p.cover(j/8.,(j+1)/8.);
   p.show();
 }
}
