// Dominance minima for clipped registers. The rank of a disagreement
// is the number of agreeing answers before it. Incomplete pairs carry
// a separate flag and are never scored as disagreements.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <vector>
using namespace std;
namespace {
constexpr int T = 4096, L = 128, N = T - L + 1;
using Reg = array<int, 10>;
using Item = uint64_t;
constexpr Item inf = numeric_limits<Item>::max();
constexpr int K = 5;
using Losses = array<Item, 3>;
struct Record {
  int cost = 1000000000;
  int count = 0;
  int first = 0;
  void add(int v, int n, int code) {
    if (v < cost)
      cost = v, count = 0, first = code;
    if (v == cost)
      count += n, first = min(first, code);
  }
  void merge(const Record &r) { add(r.cost, r.count, r.first); }
};
struct Hist {
  array<int64_t, T + 1> cells{};
  int64_t censored = 0;
  int last = 0, i = -1, j = -1;
  void put(int a, int b, int z) {
    if (z == T - b) {
      censored++;
      return;
    }
    cells[z + 1]++;
    if (z + 1 > last) {
      last = z + 1;
      i = a;
      j = b;
    }
  }
};
int main_case() {
  vector<Reg> states(N);
  vector<int> w(T), a(T);
  Reg bound{}, stride{};
  for (auto &v : states) {
    for (int k = 0; k < 10; k++) {
      cin >> v[k];
      bound[k] = max(bound[k], v[k]);
    }
  }
  for (int i = 0; i < T; i++)
    cin >> w[i] >> a[i];
  int volume = 1;
  for (int k = 0; k < 10; k++) {
    stride[k] = volume;
    volume *= bound[k] + 1;
  }
  vector<Losses> best(volume, {inf, inf, inf});
  array<Hist, K> hist{};
  for (int gap = 1; gap < N; gap++) {
    int u = 0, v = 0, z = 0;
    for (int j = T - 1; j >= gap; j--) {
      int i = j - gap;
      u = w[i] == w[j] ? u + 1 : 0;
      v = bool(a[i]) == bool(a[j]) ? v + 1 : 0;
      z = a[i] == a[j] ? z + 1 : 0;
      if (j >= N)
        continue;
      int cell = 0;
      for (int k = 0; k < 10; k++) {
        int x = states[i][k], y = states[j][k];
        cell += stride[k] * (x == y ? bound[k] : min(x, y));
      }
      array<int, K> q = {u, v, z, min(u, v), min(u, z)};
      for (int h = 0; h < K; h++) {
        hist[h].put(i, j, q[h]);
        if (h < 3 && q[h] < L) {
          Item r = (Item(q[h]) << 24) + (i << 12) + j;
          best[cell][h] = min(best[cell][h], r);
        }
      }
    }
  }
  // Every lower point in a collision box inherits its first witness.
  for (int k = 0; k < 10; k++) {
    int s = stride[k], block = s * (bound[k] + 1);
    for (int j = volume; j > 0; j -= block)
      for (int i = j - s - 1; i >= j - block; i--)
        for (int h = 0; h < 3; h++)
          best[i][h] = min(best[i][h], best[i + s][h]);
  }
  array<array<array<Record, 2>, K>, L + 1> table{};
  for (int i = 0; i < volume; i++) {
    int bits = 0, size = 1;
    for (int k = 9; k >= 0; k--) {
      unsigned v = i / stride[k] % (bound[k] + 1);
      bits += bit_width(v);
      size *= v + 1;
    }
    auto [x, y, z] = best[i];
    array<Item, K> q = {x, y, z, min(x, y), min(x, z)};
    for (int j = 0; j < K; j++) {
      int h = q[j] == inf ? L : int(q[j] >> 24);
      table[h][j][0].add(bits, 1, i);
      table[h][j][1].add(size, 1, i);
    }
  }
  for (int h = L - 1; h >= 1; h--)
    for (int j = 0; j < K; j++)
      for (int u = 0; u < 2; u++)
        table[h][j][u].merge(table[h + 1][j][u]);
  cout << volume << '\n';
  for (int j = 0; j < K; j++) {
    auto &b = hist[j];
    cout << b.last << " " << b.i << " " << b.j << " " << b.censored;
    for (int h = 1; h <= T; h++)
      if (b.cells[h])
        cout << " " << h << " " << b.cells[h];
    cout << "\n";
    for (int h = 1; h <= L; h++) {
      for (auto &r : table[h][j])
        cout << r.cost << " " << r.count << " " << r.first << " ";
      cout << "\n";
    }
  }
  return 0;
}
} // namespace
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  return main_case();
}
