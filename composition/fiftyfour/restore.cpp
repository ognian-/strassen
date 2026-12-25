// Eight checks, three erasures. Price the exact signed sums of syndromes.
// Split five free entries into three and two. The last three are forced.
// Bucket by a necessary congruence, then check every Cramer numerator.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
namespace {
using Trio = array<int, 3>;
using V = array<int, 8>;
V H[45];
Trio col[8];
int dot(Trio x, Trio y) { return x[0] * y[0] + x[1] * y[1] + x[2] * y[2]; }
Trio cross(Trio x, Trio y) {
  return {x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2],
          x[0] * y[1] - x[1] * y[0]};
}
Trio reduce3(Trio x, Trio y, int t) {
  for (int i = 0; i < 3; i++)
    x[i] -= y[i] * t;
  return x;
}
int norm(V v) {
  int a = 0;
  for (int u : v)
    a += abs(u);
  return a;
}
int physical(V v) {
  int a = 0;
  for (const V &b : H)
    a += abs(inner_product(v.begin(), v.end(), b.begin(), 0));
  return a - 1;
}
struct Record {
  int x, y, next;
};
struct Split {
  Trio pivot, adj[3], g[5];
  int free[5], D = 0;
  vector<int> bucket;
  vector<Record> tab;
  int hash(Trio x) { return ((x[0] + 77LL * x[1] + 157LL * x[2]) % D + D) % D; }
  Trio apply(Trio v) {
    return {dot(adj[0], v), dot(adj[1], v), dot(adj[2], v)};
  }
  void set() {
    for (int i = 0; i < 8; i++)
      for (int j = i + 1; j < 8; j++)
        for (int k = j + 1; k < 8; k++) {
          int m = dot(col[i], cross(col[j], col[k]));
          if (abs(m) > abs(D)) {
            pivot = {i, j, k};
            D = m;
          }
        }
    assert(D);
    auto [i, j, k] = pivot;
    adj[0] = cross(col[j], col[k]);
    adj[1] = cross(col[k], col[i]);
    adj[2] = cross(col[i], col[j]);
    if (D < 0) {
      D = -D;
      for (auto &r : adj)
        for (int &v : r)
          v = -v;
    }
    int t = 0;
    for (int a = 0; a < 8; a++)
      if (a != i && a != j && a != k) {
        free[t] = a;
        g[t++] = apply(col[a]);
      }
  }
  void build(int B) {
    bucket.assign(D, -1);
    tab.clear();
    for (int r = B; r >= 0; r--)
      for (int x = -r; x <= r; x++) {
        int z = r - abs(x);
        for (int y = -z;; y = z) {
          int h = hash(reduce3(reduce3({}, g[3], -x), g[4], -y));
          tab.push_back({x, y, bucket[h]});
          bucket[h] = int(tab.size()) - 1;
          if (y == z)
            break;
        }
      }
  }
  struct Price {
    int total = 1000000000, count = 0;
    V coeff{};
  };
  vector<Price> panel;
  void solve(int row, int B, bool all) {
    Trio e{};
    e[row] = 1;
    Trio goal = apply(e);
    panel.assign(B + 1, Price{});
    int best = B;
    V v{};
    for (int a = -B; a <= best; a++) {
      v[free[0]] = a;
      Trio u = reduce3(goal, g[0], a);
      for (int b = abs(a) - best; b <= best - abs(a); b++) {
        v[free[1]] = b;
        Trio w = reduce3(u, g[1], b);
        for (int c = abs(a) + abs(b) - best; c <= best - abs(a) - abs(b); c++) {
          v[free[2]] = c;
          int base = abs(a) + abs(b) + abs(c);
          if (base > B)
            continue;
          Trio m = reduce3(w, g[2], c);
          for (int id = bucket[hash(m)]; id >= 0; id = tab[id].next) {
            auto [x, y, next] = tab[id];
            int n = base + abs(x) + abs(y);
            if (n > min(B, best))
              break;
            Trio s = reduce3(reduce3(m, g[3], x), g[4], y);
            if (s[0] % D || s[1] % D || s[2] % D)
              continue;
            v[free[3]] = x;
            v[free[4]] = y;
            for (int i = 0; i < 3; i++) {
              n += abs(v[pivot[i]] = s[i] / D);
            }
            if (n > min(B, best))
              continue;
            int cost = physical(v);
            if (!all)
              best = n;
            Price &P = panel[n];
            P.count++;
            if (cost < P.total) {
              P.total = cost;
              P.coeff = v;
            }
          }
        }
      }
    }
    return;
  }
};
} // namespace
int main() {
  for (auto &r : H)
    for (auto &x : r)
      if (!(cin >> x))
        return 1;
  for (int i = 0; i < 45; i++)
    for (int j = i + 1; j < 45; j++)
      for (int k = j + 1; k < 45; k++) {
        for (int t = 0; t < 8; t++)
          col[t] = {H[i][t], H[j][t], H[k][t]};
        Split S;
        S.set();
        int r = 0;
        array<int, 3> bound{};
        for (int B : {16, 26, 42, 70, 120}) {
          S.build(B);
          while (r < 3) {
            S.solve(r, B, false);
            int b = 0;
            for (const auto &a : S.panel)
              if (a.count) {
                b = (a.total + 1) / 95;
                break;
              }
            if (!b)
              break;
            bound[r++] = b;
          }
          if (r == 3)
            break;
        }
        assert(r == 3);
        int cap = *max_element(bound.begin(), bound.end());
        assert(cap < 180);
        S.build(cap);
        for (r = 0; r < 3; r++) {
          S.solve(r, bound[r], true);
          cout << i << ' ' << j << ' ' << k << ' ' << r;
          int price = 1000000000;
          for (int n = 0; n <= bound[r]; n++) {
            auto &a = S.panel[n];
            if (a.total >= price)
              continue;
            assert(n == norm(a.coeff) && a.total + 1 >= 95 * n);
            price = a.total;
            cout << ' ' << n << ' ' << a.count << ' ' << price;
            for (int x : a.coeff)
              cout << ' ' << x;
          }
          assert(price < 1000000000);
          cout << '\n';
        }
      }
}
