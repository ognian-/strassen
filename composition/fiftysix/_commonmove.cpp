// LVI. Price every completion when a row bound could improve the incumbent.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;

using frame = array<int, 6>;
struct path {
  int before[2][64], cost[2][64];
  int given(int x, int y) const { return cost[0][x] + cost[1][y]; }
  int toll(int x, int y) const { return before[0][x] + before[1][y]; }
};
struct state {
  vector<path> P;
  int p[4], q[4], bound;
  void set(int x, int y, int v, int w) {
    bound = -999;
    for (int i = 0; i < int(P.size()); i++) {
      auto &f = P[i];
      p[i] = f.given(x, y) + f.given(v, w) - f.toll(x, y);
      q[i] = f.given(x, y) + f.given(x ^ v, y ^ w);
      bound = max(bound, p[i] - q[i]);
    }
  }
  int exact(const frame &U, const frame &V) const {
    int a = 999, b = 999;
    for (int i = 0; i < 4; i++) {
      int c = 0;
      for (int j = 2; j < 6; j++)
        c += P[i].given(U[j], V[j]);
      a = min(a, p[i] + c);
      b = min(b, q[i] + c);
    }
    return a - b;
  }
};
struct group {
  vector<state> S;
  vector<state *> active;
  int fixed;
  int set(int x, int y, int v, int w) {
    int bound = -999;
    fixed = -999;
    active.clear();
    for (auto &s : S) {
      s.set(x, y, v, w);
      if (s.P.size() == 1)
        fixed = max(fixed, s.bound);
      bound = max(bound, s.bound);
    }
    for (auto &s : S)
      if (s.bound > fixed)
        active.push_back(&s);
    return bound;
  }
  int extra(const frame &U, const frame &V) const {
    int b = fixed;
    for (auto s : active)
      if (s->bound > b)
        b = max(b, s->exact(U, V));
    return b - fixed;
  }
};
int dot(int i, int j) { return popcount(unsigned(i & j)) & 1; }
int gl[840][2][4];
int main() {
  for (auto &g : gl)
    for (auto &t : g)
      for (int &v : t)
        cin >> v;
  int n;
  while (cin >> n) {
    vector<group> G(n);
    for (auto &g : G) {
      int d;
      cin >> d;
      g.S.resize(d);
      for (auto &s : g.S) {
        int k;
        cin >> k;
        assert(k == 1 || k == 4);
        s.P.resize(k);
        for (auto &p : s.P) {
          for (auto &a : p.before)
            for (int &v : a)
              cin >> v;
          for (auto &a : p.cost)
            for (int &v : a)
              cin >> v;
        }
      }
    }
    int best = -999, n1 = 0, n2 = 0, n3 = 0, raw = -999, dest = -999;
    frame witness{};
    for (int x = 1; x < 64; x++)
      for (int y = 1; y < 64; y++)
        if (!dot(x, y)) {
          int cap = 0;
          for (auto &g : G) {
            int b = -999;
            for (auto &s : g.S)
              for (auto &p : s.P)
                b = max(b, p.given(x, y) - p.toll(x, y));
            cap += b;
          }
          raw = max(raw, cap);
          if (cap <= best)
            continue;
          n1++;
          for (int v = 1; v < 64; v++)
            if (dot(v, y))
              for (int w = 1; w < 64; w++)
                if (dot(x, w) && !dot(v, w)) {
                  int sum = 0, base = 0;
                  vector<const group *> pending;
                  for (auto &g : G) {
                    sum += g.set(x, y, v, w);
                    base += g.fixed;
                    if (!g.active.empty())
                      pending.push_back(&g);
                  }
                  assert(sum <= cap);
                  dest = max(dest, sum);
                  if (sum <= best)
                    continue;
                  n2++;
                  int u[16] = {}, b[16] = {}, l = 1;
                  for (int i = 1; i < 64; i++)
                    if (!dot(y, i) && !dot(w, i) &&
                        find(u, u + l, i) == u + l) {
                      for (int k = 0; k < l; k++)
                        u[k + l] = i ^ u[k];
                      l *= 2;
                    }
                  assert(l == 16);
                  for (int i = 1; i < 64; i++)
                    if (!dot(x, i) && !dot(v, i)) {
                      int t = 0;
                      for (int k = 0; k < 4; k++)
                        t |= dot(i, u[1 << k]) << k;
                      assert(t && !b[t]);
                      b[t] = i;
                    }
                  for (const auto &g : gl) {
                    n3++;
                    frame U = {v, x}, V = {y, w};
                    for (int k = 0; k < 4; k++) {
                      U[k + 2] = u[g[0][k]];
                      V[k + 2] = b[g[1][k]];
                    }
                    int val = base;
                    for (auto h : pending)
                      val += h->extra(U, V);
                    assert(val <= sum);
                    if (val > best) {
                      best = val;
                      witness = U;
                    }
                    if (best == sum)
                      break;
                  }
                }
        }
    cout << raw << " " << dest << " " << best << " " << n1 << " " << n2 << " "
         << n3;
    for (int i : witness)
      cout << " " << i;
    cout << endl;
  }
}
