// All promoted multisets for three boards, with repetitions left in.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
constexpr int n = 9;
using U = unsigned long;
struct Col {
  array<int, 6> line;
  array<int, n> x;
};
vector<Col> charts, pools;
// Pair i/2, role i%2. Low bits are spokes, high bits the opposite sides.
int S(int i) {
  return i % 2 ? (7 ^ (1 << (i / 2))) | (8 << (i / 2)) : 56 | (1 << (i / 2));
}
void setup(Col &c, int j, int seen) {
  if (j == n) {
    for (int m : c.line)
      if (popcount(static_cast<unsigned>(m)) < 4)
        return;
    charts.push_back(c);
    if (is_sorted(c.x.begin(), c.x.end()))
      pools.push_back(c);
    return;
  }
  for (int i = 0; i < 6 && i / 2 <= seen; ++i) {
    c.x[j] = i;
    for (int t = S(i); t; t &= t - 1)
      c.line[countr_zero(static_cast<unsigned>(t))] |= 1 << j;
    setup(c, j + 1, max(seen, i / 2 + 1));
    for (int t = S(i); t; t &= t - 1)
      c.line[countr_zero(static_cast<unsigned>(t))] ^= 1 << j;
  }
}
using Triple = array<int, n>;
set<Triple> cases;
U scanned, paircases, solved, attempts;

void generate(Col &v, Col &w) {
  for (int j = 1; j < n; ++j)
    if (v.x[j] == v.x[j - 1] && w.x[j] < w.x[j - 1])
      return;
  ++scanned;
  // In a tight pair of rows the last two letters must be complementary.
  int a[n]{};
  int need[36], sz = 0;
  for (int x : v.line)
    for (int y : w.line) {
      int m = x & y;
      if (!(m & (m - 1)))
        return;
      if (popcount(static_cast<unsigned>(m)) == 2) {
        a[countr_zero(static_cast<unsigned>(m))] |= m;
        a[bit_width(static_cast<unsigned>(m)) - 1] |= m;
      }
      need[sz++] = m;
    }
  int color[n], par[n];
  fill_n(color, n, -1);
  int order = 0;
  for (int root = 0; root < n; root++)
    if (color[root] < 0) {

      int todo = 1 << root;
      color[root] = order++;
      par[root] = 0;
      while (todo) {
        int i = countr_zero(static_cast<unsigned>(todo));
        todo &= todo - 1;
        for (int t = a[i] & ~(1 << i); t; t &= t - 1) {
          int j = countr_zero(static_cast<unsigned>(t));
          if (color[j] >= 0) {
            if (par[j] == par[i])
              return;
          } else {
            color[j] = color[i];
            par[j] = 1 - par[i];
            todo |= 1 << j;
          }
        }
      }
    }
  ++paircases;
  // Check each residual as soon as its last component is assigned.
  int req[n][36], nr[n]{};
  for (int t = 0; t < sz; t++) {
    int top = 0;
    for (int z = need[t]; z; z &= z - 1)
      top = max(top, color[countr_zero(static_cast<unsigned>(z))]);
    req[top][nr[top]++] = need[t];
  }
  int label[n]{};
  auto dfs = [&](auto &self, int j, int seen) -> void {
    if (j == order) {
      ++solved;
      Triple t;
      for (int i = 0; i < n; ++i)
        t[i] = 36 * v.x[i] + 6 * w.x[i] + (label[color[i]] ^ par[i]);
      sort(t.begin(), t.end());
      cases.insert(t);
      return;
    }
    for (int i = 0; i < 6 && i / 2 <= seen; ++i) {
      label[j] = i;
      ++attempts;
      bool ok = true;
      for (int k = 0; k < nr[j]; k++) {
        int code = 0;
        for (int z = req[j][k]; z; z &= z - 1) {
          int b = countr_zero(static_cast<unsigned>(z));
          code |= S(label[color[b]] ^ par[b]);
        }
        if (code != 63) {
          ok = false;
          break;
        }
      }
      if (ok)
        self(self, j + 1, max(seen, i / 2 + 1));
    }
  };
  dfs(dfs, 0, 0);
}
vector<array<int, 216>> sym;
void transforms() {
  array<int, 3> a = {0, 1, 2};
  vector<array<int, 3>> group;
  do
    group.push_back(a);
  while (next_permutation(a.begin(), a.end()));
  for (auto g : group)
    for (auto p : group)
      for (auto q : group)
        for (auto r : group) {
          auto map = [](int x, array<int, 3> y) {
            return 2 * y[x / 2] + (x % 2);
          };
          array<int, 216> tab;
          for (int x = 0; x < 216; x++) {
            int u[] = {map(x / 36, p), map((x / 6) % 6, q), map(x % 6, r)};
            tab[x] = 36 * u[g[0]] + 6 * u[g[1]] + u[g[2]];
          }
          sym.push_back(tab);
        }
}
void representatives() {
  transforms();
  Triple t{};
  int saved = 0, repeat = 0;
  while (!cases.empty()) {
    auto x = *cases.begin();
    if (adjacent_find(x.begin(), x.end()) != x.end())
      ++repeat;
    for (int i = 0; i < n; ++i)
      cout << x[i] << (i == n - 1 ? '\n' : ' ');
    ++saved;
    for (auto &g : sym) {
      for (int j = 0; j < n; ++j)
        t[j] = g[x[j]];
      sort(t.begin(), t.end());
      cases.erase(t);
    }
  }
  fprintf(stderr, "classes %d repeats %d\n", saved, repeat);
}

int main() {
  Col c{};
  setup(c, 0, 0);
  fprintf(stderr, "%d %zu %zu\n", n, pools.size(), charts.size());
  for (auto &v : pools)
    for (auto &w : charts)
      generate(v, w);
  fprintf(stderr, "attempted %lu solved %lu unique %zu\n", attempts, solved,
          cases.size());
  representatives();
  fprintf(stderr, "scanned %lu pairs %lu\n", scanned, paircases);
}
