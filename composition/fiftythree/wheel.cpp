// Exclude every global maximizer outside the stated neighborhoods.
// All interval operations use signed integers and outward rounding.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <map>

using namespace std;
using Z = int64_t;
using W = __int128;
constexpr Z D = Z(1) << 36;
constexpr W limit = W(1) << 60;
Z cast(W n) {
  assert(-limit < n && n < limit);
  return Z(n);
}
Z down(W n, Z d) {
  assert(d > 0);
  return cast(n >= 0 ? n / d : -((-n + d - 1) / d));
}
Z up(W n, Z d) { return -down(-n, d); }
Z root(Z a) {
  assert(a >= 0);
  W v = W(a) * D;
  Z r = Z(sqrt(double(v)));
  while (W(r) * r > v)
    --r;
  while (W(r + 1) * (r + 1) <= v)
    ++r;
  return r;
}
struct I {
  Z l, h;
  I(Z a, Z b) : l(a), h(b) { assert(a <= b); }
  I(Z a = 0) : l(cast(W(a) * D)), h(l) {}
  I operator-() const { return I(-h, -l); }
  friend I operator+(I x, I y) { return I(cast(x.l + y.l), cast(x.h + y.h)); }
  friend I operator-(I x, I y) { return x + (-y); }
  friend I operator*(I x, I y) {
    W a = W(x.l) * y.l, b = W(x.l) * y.h, c = W(x.h) * y.l, d = W(x.h) * y.h;
    return I(down(min({a, b, c, d}), D), up(max({a, b, c, d}), D));
  }
  friend I operator/(I x, I y) {
    assert(y.l > 0);
    return I(down(W(x.l) * D, x.l >= 0 ? y.h : y.l),
             up(W(x.h) * D, x.h >= 0 ? y.l : y.h));
  }
  I sq() const {
    auto z = (*this) * (*this);
    return I(max<Z>(0, z.l), z.h);
  }
  I rt() const { return I(root(l), root(h) + 1); }
};
using P = array<I, 4>;

struct Pair {
  I x, y, w, r;
  bool smooth;
  Pair(I a, I b, bool rim) {
    I p = a * b;
    smooth = p.h < D && (!rim || a.l + b.l > 0);
    Z q = p.h < D ? (p / (1 - p)).rt().h : 0;
    auto s = [&](I t) {
      // w*(1-t) <= sqrt(t*(1-t)), valid even when ab tends to one.
      I k = (t * (1 - t)).rt();
      Z hi = min(k.h, D / 2);
      if (q)
        hi = min(hi, up(W(q) * (D - t.l), D));
      Z lo = down(W(w.l) * (D - t.h), D);
      return I(lo, hi);
    };
    Z d = down(W(p.l) * D, D - p.l);
    // When p.h == D only the lower endpoint of w is used.
    w = I(root(d), q ? q : root(d));
    x = s(a);
    y = s(b);
    if (!rim)
      return;
    Z b0 = a.l, b1 = b.l;
    // Monotone AM-GM bound at the two lower endpoints.
    I i(b0, b0), k(b1, b1);
    Z cap = ((1 - i) * (1 - k) / (1 - i * k)).rt().h;
    Z hi = min(D / 2, up(cap, 2));
    I J = a * (1 - b) + b * (1 - a);
    if (q && J.l > 0)
      hi = min(hi, (w * (1 - a) * (1 - b) / J).h);
    r = I(0, hi);
  }
};
struct Proof {
  int j;
  P goal;
  Z lower;
  map<pair<int, int>, Z> info;
  Z best = 0;
  Z close = 0;
  Proof(int k, P box, Z bound) : j(k), goal(box), lower(bound) {}
  int classify(const P &u) {
    bool ok = true;
    for (int i = 0; i < 4; i++)
      ok &= goal[i].l <= u[i].l && goal[i].h >= u[i].h;
    if (ok) {
      close++;
      return 1;
    }
    array<Pair, 4> H = {Pair(u[0], u[1], 0), Pair(u[1], u[2], 0),
                        Pair(u[2], u[3], 1), Pair(u[3], u[0], 1)};
    P s;
    bool smooth = true;
    for (int i = 0; i < 4; i++) {
      s[i] = H[i].x + H[(i + 3) % 4].y;
      smooth &= H[i].smooth;
    }
    I A = s[3], B = s[0], C = s[1] + s[2], S = A + B + C;
    // First increase both A and B. The derivative in C now
    // has the sign of A-j*B.
    Z z = A.h, w = B.h;
    Z v = z >= j * w ? C.h : C.l;
    Z bound = H[2].r.h + (1 + j) * H[3].r.h;
    if (z)
      bound += up(W(z) * (v + (1 + j) * w), v + z + w);
    if (bound < lower) {
      best = max(bound, best);
      return 0;
    }
    if (!smooth || S.l < D / 32)
      return -1;
    I e = S.sq(), t = A * (A - j * B) / e;
    P g{A * (A + j * (A + C)) / e, t, t, (B + C) * (B + C + j * B) / e};
    for (int i : {3, 0, 2, 1}) {
      I a = u[i], f = 0;
      if (a.l < D / 1024)
        continue;
      bool valid = true;
      for (int k : {(i + 3) % 4, (i + 1) % 4}) {
        int h = (i + 1) % 4 == k ? i : k;
        I b = u[k], p = 1 - a * b;
        if (p.l < D / 1024) {
          valid = false;
          break;
        }
        I d = g[i] * (1 - a - 2 * a * p) + g[k] * (1 - b);
        if (h >= 2) {
          I L = a * (1 - b) + b * (1 - a);
          if (L.l < D / 512) {
            valid = false;
            break;
          }
          I N = (b - a) * (1 - a) - 2 * (a * (1 - b)).sq();
          d = d + (1 + (h == 3) * j) * (1 - b) * N / L.sq();
        }
        f = f + H[h].w * d / p;
      }
      // f encloses 2*a times the partial derivative.
      if (valid && (f.h < 0 || (f.l > 0 && a.h < D)))
        return 2 + i;
    }
    return -1;
  }
  void visit(P u, int level) {
    int result = classify(u);
    if (result >= 0) {
      info[{level, result}]++;
      return;
    }
    int k = level % 4;
    I a = u[k];
    Z m = (a.l + a.h) / 2;
    if (m <= a.l) {
      for (auto t : u)
        cerr << t.l << ' ' << t.h << '\n';
    }
    assert(m > a.l);
    u[k] = I(a.l, m);
    visit(u, level + 1);
    u[k] = I(m, a.h);
    visit(u, level + 1);
  }
  void run() {
    I a(0, D);
    visit({a, a, a, a}, 0);
    assert(close > 0 && best < lower);
    cout << j << ' ' << D << ' ' << lower << ' ' << best << '\n';
    for (auto [k, count] : info)
      cout << k.first << ' ' << k.second << ' ' << count << '\n';
    cout << -1 << '\n' << flush;
  }
};
int main() {
  int j;
  Z z;
  while (cin >> j >> z) {
    P box;
    for (auto &t : box)
      cin >> t.l >> t.h;
    Proof(j, box, z).run();
  }
}
