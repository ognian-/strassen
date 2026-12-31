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
    L = pt(mode == 0 ? v : m, T(0));
    if (mode > 0)
      t = L.f(x);
  }
};
static bool transverse = false;
template <class T> array<T, 3> eq(T m, T n, T w, T u, int k) {
  if (transverse) {
    Shape<T> b(T(40), n, u, k);
    return {n - (m + 37) / 2, 6 - w, (k == 2 ? b.B : b.S).F(b.t, b.c)};
  }
  Shape<T> a(m, n, w, -1), b(m, n, u, k);
  auto R = a.R, P = a.P;
  T z = 5 + 2 * radical(T(6)), h = (1 + z) * R.p;
  T y = 2 * R.beta() / (h + radical(sq(h) - 4 * z * R.beta()));
  T s = a.S.p;
  T div = R.g * (a.c - s) / ((R.p - a.x) * (R.p - y)) +
          P.g * (z * y - s) / ((P.p - a.x) * (P.p - y));
  return {a.S.F(a.t, a.c), div, (k == 2 ? b.B : b.S).F(b.t, b.c)};
}
using V = array<double, 3>;
using M = array<V, 3>;
M inverse(M J) {
  M C{};
  for (int i = 0; i < 3; i++)
    C[i][i] = 1;
  for (int i = 0; i < 3; i++) {
    double piv = J[i][i];
    assert(abs(piv) > 1e-10);
    for (int j = 0; j < 3; j++) {
      J[i][j] /= piv;
      C[i][j] /= piv;
    }
    for (int a = 0; a < 3; a++)
      if (a != i) {
        double d = J[a][i];
        for (int j = 0; j < 3; j++) {
          J[a][j] -= d * J[i][j];
          C[a][j] -= d * C[i][j];
        }
      }
  }
  return C;
}
V center(double m, int k, M *save = nullptr) {
  V x{31.575 + .47 * (m - 27), 5.595 + .085 * (m - 27), 5.9 - .09 * (m - 30.7)};
  for (int n = 0; n < 6; n++) {
    auto g = eq(m, x[0], x[1], x[2], k);
    M J{};
    for (int j = 0; j < 3; j++) {
      auto y = x;
      y[j] += 1e-5;
      auto h = eq(m, y[0], y[1], y[2], k);
      for (int i = 0; i < 3; i++)
        J[i][j] = (h[i] - g[i]) * 1e5;
    }
    auto C = inverse(J);
    if (save)
      *save = C;
    for (int i = 0; i < 3; i++)
      for (int j = 0; j < 3; j++)
        x[i] -= C[i][j] * g[j];
  }
  return x;
}
using Vec = array<I, 3>;
Vec applyM(const M &C, Vec v) {
  Vec r{};
  for (int i = 0; i < 3; i++)
    for (int j = 0; j < 3; j++)
      r[i] = r[i] + C[i][j] * v[j];
  return r;
}
I span(double a, double d) { return I(a) + I(-d, d); }
array<double, 8> geometry(I Y, I v, I u, int k, const Shape<D> *box = nullptr) {
  I q = Y + u;
  auto W = Shape<I>(Y, v, u, k);
  auto Z = W.Z, P = W.P, R = W.R, S = W.S, L = W.L, B = W.B;
  auto l = L.p, z = Z.p, p = P.p, r = R.p, s = S.p, xx = W.x, t = W.t, c = W.c;
  if (box) {
    Shape<I> central{(I(Y.l) + Y.h) / 2, (I(v.l) + v.h) / 2, (I(u.l) + u.h) / 2,
                     k};
    auto range = [](I value, D f) {
      I step = I(-1, 1) * (I(1) / 256 + 0x1p-42);
      return value + step * f.d[0] + step * f.d[1] + step * f.d[3];
    };
    xx = range(central.x, box->x);
    t = range(central.t, box->t);
    c = range(central.c, box->c);
  }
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
            U.p - t, c - U.p, lo - l, t - lo, hi - t, cut - hi, s - cut});
  guard(2, {lo * z - Z.beta(), p + hi * (p - 1) - P.beta(), P.F(l, U.p),
            Z.F(l, U.p), Z.F(l, s), Z.F(L.f(cut), S.f(cut))});
  guard(3, {d / 3 - ratio(Y + v, 0), e / 3 - ratio(Y, 0), pt(Y, I(0)).F(t, c),
            pt(Y + v, I(0)).F(xx, t), ratio(q + v, v) - d * (q + 1) / (q - 1),
            e / (1 + 2 / (2 * v + 1)) - ratio(Y + v + u, v + u),
            v + I(1) / 2 - sq((2 * q + 3) * e) / (2 * (2 * q + 1))});
  if (k == 0)
    guard(3, {q - W.v});
  if (!box && (k == 2 || transverse))
    guard(3, {d / 3 - ratio(Y, 0)});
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
  if (k == 2) {
    I h0 = I(1) / 1000, mid = t + h0;
    I ax = (l - xx) / (mid - l), az = (c - B.p) / (B.p - mid);
    I as = (h0 * (c - s) + S.F(t, c)) / (s - mid);
    guard(6, {B.p - mid, cut - mid, B.f(p) - lo,
              ax * (c - z) + az * (xx - z) + h0 * ax * az});
    guard(7, {h0 * ax * (c - z) + (xx - z + h0 * ax) * as});
  }
  return checks;
}
struct Cover {
  int k, n = 0, near[3] = {}, failure = 0;
  double contraction = 0, margin[8], dlo[5], dhi[5];
  array<array<I, 4>, 3> events;
  bool tile(double a, double b) {
    double m = (a + b) * .5, h = (b - a) * .5;
    M C{};
    V x = center(m, k, &C);
    Vec X = {span(x[0], h), span(x[1], h), span(x[2], h)};
    I Y(a, b);
    auto G = eq(D(Y, 0), D(X[0], 1), D(X[1], 2), D(X[2], 3), k);
    auto res = applyM(C, eq(I(m), I(x[0]), I(x[1]), I(x[2]), k));
    auto dm = applyM(C, {G[0].d[0], G[1].d[0], G[2].d[0]});
    I norms[3] = {};
    for (int j = 0; j < 3; j++) {
      auto u = applyM(C, {G[0].d[1 + j], G[1].d[1 + j], G[2].d[1 + j]});
      for (int i = 0; i < 3; i++)
        norms[i] = norms[i] + (u[i] - (i == j)).mag();
    }
    double ctr = 0;
    for (int i = 0; i < 3; i++)
      ctr = max(ctr, (norms[i] + I(res[i].mag()) / h + dm[i].mag()).h);
    for (double y : {a, b}) {
      double rad = 0x1p-22;
      V z = center(y, k);
      auto v = applyM(C, eq(I(y), I(z[0]), I(z[1]), I(z[2]), k));
      for (int i = 0; i < 3; i++) {
        if (!span(z[i], rad).inside(X[i]))
          return false;
        ctr = max(ctr, (norms[i] + I(v[i].mag()) / rad).h);
      }
    }
    if (ctr >= 1)
      return false;
    failure = 1;
    auto A = G[0].d, H = G[1].d, J = G[2].d;
    auto det = A[1] * H[2] - A[2] * H[1];
    if (det.h >= 0 || J[3].h >= 0)
      return false;
    I dn = (A[2] * H[0] - A[0] * H[2]) / det,
      dw = (A[0] * H[1] - A[1] * H[0]) / det;
    I du = (0 - J[0] - J[1] * dn) / J[3];
    auto drift = [&](D r) { return r.d[0] + r.d[1] * dn + r.d[3] * du; };
    Shape<D> T(transverse ? D(40) : D(Y, 0), D(X[0], 1), D(X[2], 3), k);
    if (transverse)
      Y = 40;
    I rshift = k == 0 ? drift(T.R.F(T.x, T.t)) : T.R.F(T.x, T.t).v;
    I vshift = k < 2 && !transverse ? 1 - drift(T.v) : Y - T.v.v;
    I zshift = k == 0   ? T.B.F(T.t, T.c).v
               : k == 1 ? 0 - drift(T.B.F(T.t, T.c))
                        : drift(T.S.F(T.t, T.c));
    auto checks = geometry(Y, X[0], X[2], k);
    checks[0] = min(
        {dn.l, transverse ? 1. : dw.l, -du.h, rshift.l, vshift.l, zshift.l});
    if (!transverse && ((k < 2 ? J[0].l : -J[0].h) <= 0 || J[1].h >= 0))
      return false;
    for (int j = 0; j < 8; j++)
      if (checks[j] <= 0) {
        failure = 10 + j;
        return false;
      }
    I slopes[5] = {dn, dw, du, vshift, zshift};
    for (int j = 0; j < 5; j++) {
      dlo[j] = min(dlo[j], slopes[j].l);
      dhi[j] = max(dhi[j], slopes[j].h);
    }
    for (int i = 0; i < 8; i++)
      margin[i] = min(margin[i], checks[i]);
    for (int j = 0; j < 3; j++) {
      auto E = events[j];
      if (E[0].inside(I(a, b)) && E[1].inside(X[0]) && E[2].inside(X[1]) &&
          E[3].inside(X[2]))
        ++near[j];
    }
    contraction = max(contraction, ctr);
    ++n;
    return true;
  }
  void cover(double a, double b) {
    failure = 0;
    if (tile(a, b))
      return;
    if ((b - a) < 0x1p-18) {
      fprintf(stderr, "failed %d %.15f %d\n", k, a, failure);
      exit(2);
    }
    cover(a, (a + b) * .5);
    cover((a + b) * .5, b);
  }
  void print(int first, int last) {
    fill(margin, margin + 8, 1e10);
    fill(dlo, dlo + 5, 1e10);
    fill(dhi, dhi + 5, -1e10);
    for (int j = first; j < last; j++)
      cover(j / 128., (j + 1) / 128.);
    printf("%d %d %d %d %d %d %d %d", k, first, last, n,
           int(up(contraction * 1e8)) + 1, near[0], near[1], near[2]);
    for (int i = 0; i < (k == 2 ? 8 : 6); i++)
      printf(" %lld", (long long)floor(down(margin[i] * 1e10)));
    for (int i = 0; i < 5; i++)
      printf(" %lld %lld", (long long)floor(down(dlo[i] * 1e8)),
             (long long)ceil(up(dhi[i] * 1e8)));
    printf("\n");
    fflush(stdout);
  }
};
struct Box {
  int tiles = 0;
  double guard = 1, bracket = 1, plo[5], phi[5];
  void prove() {
    fill(plo, plo + 5, 1.);
    fill(phi, phi + 5, -1.);
    const double h = 1. / 256.;
    // The entire enclosing u interval is checked in pieces.
    for (int i = 5088; i < 5264; i++)
      for (int j = 4824; j < 4852; j++) {
        I A(i / 128., (i + 1) / 128.), N(j / 128., (j + 1) / 128.);
        double m = (A.l + A.h) * .5, n = (N.l + N.h) * .5;
        for (int z = 96; z < 106; z++) {
          Shape<D> T(D(A), D(N), D(I(z, z + 1) / 20, 3), 1);
          assert(T.B.F(T.t, T.c).d[3].h < 0 && T.S.F(T.t, T.c).d[3].h < 0);
        }
        I widths[2], slopes[5];
        for (int k = 1; k <= 2; k++) {
          auto f = [&](auto v) {
            using T = decltype(v);
            Shape<T> g(T(m), T(n), v, k);
            return (k == 1 ? g.S : g.B).F(g.t, g.c);
          };
          double u = 5;
          for (int s = 0; s < 5; s++)
            u -= f(u) * 1e-5 / (f(u + 1e-5) - f(u));
          I W = span(u, h);
          widths[k - 1] = W;
          assert(W.inside(I(24, 26.5) / 5));
          Shape<D> T(D(A, 0), D(N, 1), D(W, 3), k);
          auto G = (k == 2 ? T.B : T.S).F(T.t, T.c);
          I wall =
              0 - G.d[3] - G.d[0].mag() - G.d[1].mag() - I(f(I(u)).mag()) / h;
          assert(wall.l > 0);
          bracket = min(bracket, wall.l);
          slopes[2 * k - 2] = (0 - G.d[0]) / G.d[3];
          slopes[2 * k - 1] = (0 - G.d[1]) / G.d[3];
          auto checks = geometry(A, N, W, k, &T);
          auto gap = D(A, 0) - T.v;
          Shape<I> central{I(m), I(n), I(u), k};
          I lower = I(m) - central.v -
                    h * (I(gap.d[0].mag()) + gap.d[1].mag() + gap.d[3].mag());
          checks[0] = min(T.R.F(T.x, T.t).v.l, lower.l);
          for (int a = 0; a < 8; a++) {
            double w = checks[a];
            if (w <= 0) {
              fprintf(stderr, "bad %d %d %d %d %.9f\n", i, j, k, a, w);
              exit(2);
            }
            guard = min(guard, w);
          }
        }
        assert(slopes[0].l > 0 && slopes[2].h < 0 && slopes[1].h < 0 &&
               slopes[3].h < slopes[1].l);
        slopes[4] = (slopes[3] - slopes[1]) / (slopes[0] - slopes[2]);
        for (int s = 0; s < 5; s++) {
          plo[s] = min(plo[s], slopes[s].l);
          phi[s] = max(phi[s], slopes[s].h);
        }
        if (i == 5088)
          assert(widths[0].h < widths[1].l);
        if (i == 5263)
          assert(widths[0].l > widths[1].h);
        ++tiles;
      }
    printf("%d %lld %lld", tiles, (long long)floor(down(guard * 1e10)),
           (long long)floor(down(bracket * 1e10)));
    for (int s = 0; s < 5; s++)
      printf(" %lld %lld", (long long)floor(down(plo[s] * 1e8)),
             (long long)ceil(up(phi[s] * 1e8)));
    printf("\n");
  }
};
int main() {
  array<array<I, 4>, 3> events;
  for (auto &a : events)
    for (auto &v : a) {
      int y;
      assert(scanf("%d", &y) == 1);
      v = I(y) / 10000000 + I(-1, 1) / 10000000;
    }
  int first[] = {3932, 5062, 5212, 4736, 4964},
      last[] = {5066, 5214, 5264, 4970, 5008};
  for (int j = 0; j < 5; j++) {
    transverse = j >= 3;
    if (j == 3)
      for (auto &v : events[0]) {
        int y;
        assert(scanf("%d", &y) == 1);
        v = I(y) / 10000000 + I(-1, 1) / 10000000;
      }
    Cover runner;
    runner.k = transverse ? j - 2 : j;
    runner.events = events;
    runner.print(first[j], last[j]);
  }
  Box().prove();
}
