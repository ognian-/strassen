// Independent control on all individual vertices, with no word aggregation.
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

using namespace std;
constexpr int N = 287, A = 108, L = 5;
using Z = uint64_t;
struct Set {
  array<Z, L> mask{};
  bool has(int j) const { return (mask[j >> 6] >> (j & 63)) & 1; }
  void set(int j) { mask[j >> 6] |= Z(1) << (j & 63); }
  bool operator==(const Set &) const = default;
};
using Graph = array<Set, N>;
int order[A][N];
Set below[A][N];
Graph base;
Z steps = 0, edges = 0;

bool sweep(Graph &g, int k, bool apply) {
  bool change = false;
  for (int h = 0; h < N; h++) {
    int u = order[k][h];
    int j = h + 1;
    while (j < N && !g[u].has(order[k][j]))
      j++;
    if (j == N)
      continue;
    int t = order[k][j];
    // Connect the greatest lower neighbor to every other lower
    // neighbor. The rest of the clique is created later in the sweep.
    for (int a = 0; a < L; a++) {
      Z v = g[u].mask[a] & below[k][h].mask[a] & ~g[t].mask[a];
      if (!v)
        continue;
      if (!apply)
        return true;
      change = true;
      g[t].mask[a] |= v;
      edges += popcount(v);
      for (; v; v &= v - 1)
        g[64 * a + countr_zero(v)].set(t);
    }
  }
  return change;
}

void close(Graph &g, const vector<int> &keys) {
  bool change;
  do {
    change = false;
    for (int k : keys) {
      change |= sweep(g, k, true);
      ++steps;
    }
  } while (change);
}

int main() {
  int m;
  cin >> m;
  for (int i = 0; i < N; i++)
    base[i].set(i);
  while (m--) {
    int u, v;
    cin >> u >> v;
    base[u].set(v);
    base[v].set(u);
  }
  for (int k = 0; k < A; k++) {
    for (int &j : order[k]) {
      cin >> j;
      assert(0 <= j && j < N);
    }
    Set S;
    for (int h = N; h-- > 0;) {
      int u = order[k][h];
      assert(!S.has(u));
      below[k][h] = S;
      S.set(u);
    }
  }
  int n;
  cin >> n;
  vector<Graph> catalog(n);
  for (int i = 0; i < n; i++) {
    int count;
    Z mask[2];
    cin >> count >> mask[0] >> mask[1];
    vector<int> keys;
    for (int k = 0; k < A; k++)
      if ((mask[k / 54] >> (k % 54)) & 1)
        keys.push_back(k);
    auto &g = catalog[i];
    g = base;
    close(g, keys);
    int present = 0;
    for (auto r : g)
      for (auto v : r.mask)
        present += popcount(v);
    assert(2 * count + present == N * N);
    Z expected[2];
    cin >> expected[0] >> expected[1];
    for (int k = 0; k < A; k++)
      assert(bool((expected[k / 54] >> (k % 54)) & 1) != sweep(g, k, false));
  }
  assert(!cin.fail());
  cout << steps << ' ' << edges << '\n';
  int ref, h;
  Z checks = 0;
  while (cin >> ref >> h) {
    assert(ref >= 0 && ref < n && h > 0);
    vector<int> r(h);
    for (auto &k : r) {
      cin >> k;
      assert(k >= 0 && k < A);
    }
    assert(!cin.fail());
    Graph g = base;
    close(g, r);
    assert(g == catalog[ref]);
    checks++;
  }
  cout << steps << ' ' << edges << ' ' << checks << '\n';
}
