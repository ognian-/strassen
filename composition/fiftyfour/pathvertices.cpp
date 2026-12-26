// Compare every individual edge with a physical sweep on 287 vertices.
// Repeat all single-order stability tests using the LIII pivot lemma.
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <omp.h>
#include <vector>
using namespace std;
using id = uint16_t;
using wide = unsigned long long;
constexpr int N = 287, L = 5;
struct Set {
  array<wide, L> b{};
  void add(int v) { b[v / 64] |= 1ull << (v % 64); }
  bool has(int v) const { return b[v / 64] >> (v % 64) & 1; }
};
using Graph = array<Set, N>;
struct Order {
  array<id, N> p{};
  Graph lower{};
  void read() {
    assert(fread(p.data(), 2, N, stdin) == N);
    Set seen;
    for (int k = N; k-- > 0;) {
      id v = p[k];
      assert(v < N && !seen.has(v));
      lower[k] = seen;
      seen.add(v);
    }
  }
  template <bool apply> bool sweep(Graph &g) const {
    bool changed = false;
    for (int i = 0; i < N; i++) {
      id u = p[i];
      int j = i + 1;
      while (j < N && !g[u].has(p[j]))
        ++j;
      if (j == N)
        continue;
      int v = p[j];
      for (int k = 0; k < L; k++) {
        wide r = g[u].b[k] & lower[i].b[k] & ~g[v].b[k];
        if (!r)
          continue;
        if constexpr (!apply)
          return true;
        changed = true;
        g[v].b[k] |= r;
        while (r) {
          g[k * 64 + countr_zero(r)].add(v);
          r &= r - 1;
        }
      }
    }
    return changed;
  }
};

vector<id> read(size_t n) {
  vector<id> x(n);
  assert(fread(x.data(), 2, n, stdin) == n);
  return x;
}
int main() {
  auto dims = read(6);
  int n = dims[0], m = dims[1], w = dims[2], d = dims[3], a = dims[4],
      r = dims[5];
  Graph base;
  for (int j = 0; j < N; j++)
    base[j].add(j);
  auto edges = read(a * 2);
  for (int j = 0; j < a; j++) {
    int u = edges[2 * j], v = edges[2 * j + 1];
    base[u].add(v);
    base[v].add(u);
  }
  auto pairs = read(3 * r);
  vector<Order> orders(m);
  for (auto &o : orders)
    o.read();
  auto paths = read(n * d);
  vector<unsigned char> expected(n * w);
  assert(fread(expected.data(), 1, expected.size(), stdin) == expected.size());
  int c = (m + 7) / 8;
  vector<unsigned char> stable(c * n);
  assert(fread(stable.data(), 1, stable.size(), stdin) == stable.size());
  auto new_graph = read(n);
  wide sweeps = 0, tests = 0, left = 0, checked = 0;
#pragma omp parallel for schedule(dynamic, 32)                                 \
    reduction(+ : sweeps, tests, left, checked)
  for (int i = 0; i < n; ++i) {
    Graph g = base;
    bool changed = true;
    while (changed) {
      changed = false;
      for (int h = 0; h < d && paths[i * d + h]; ++h) {
        id k = paths[i * d + h] - 1;
        assert(k < m);
        changed |= orders[k].sweep<true>(g);
        ++sweeps;
      }
    }
    for (int j = 0; j < r; j++) {
      int u = pairs[3 * j], v = pairs[3 * j + 1], f = pairs[3 * j + 2];
      bool e = expected[i * w + f / 8] >> (f % 8) & 1;
      assert(g[u].has(v) == e && g[v].has(u) == e);
      ++checked;
    }
    if (!new_graph[i])
      continue;
    for (int k = 0; k < m; k++) {
      bool fixed = !orders[k].sweep<false>(g);
      assert(fixed == bool(stable[i * c + k / 8] >> (k % 8) & 1));
      ++tests;
      left += fixed;
    }
  }
  printf("%llu %llu %llu %llu\n", sweeps, checked, tests, left);
}
