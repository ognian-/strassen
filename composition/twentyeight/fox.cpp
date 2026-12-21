// Complementary minors for all two-row losses, evaluated on one fixed
// degree-five grid. A successful rank check is a rational certificate.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
constexpr int P = 1009, N = 441, M = 18, D = 1 << 18;
using Row = array<int, M>;
using Col = array<int, N>;
using Basis = array<Row, 6>;
Basis plane[3][3];
int inv[P] = {};
int pivot[N];
vector<int> by[8];
int all[D], count7;
vector<Col> table;
array<Col, N> echelon;
int rank0 = 0;

void eval(int a, int b, array<int, 3> x, array<int, 3> y, int idx) {
  Row rows[12] = {};
  for (int j = 0; j < 12; j++) {
    for (int h = 0; h < 3; h++) {
      auto &p = plane[j < 6 ? a : b][h][j % 6];
      int f = j < 6 ? x[h] : y[h];
      for (int l = 0; l < M; l++)
        rows[j][l] = (rows[j][l] + f * p[l]) % P;
    }
  }
  int n = 0;
  bool piv[M] = {};
  int pos[11] = {};
  for (int i = 0; i < M; i++) {
    int j = n;
    while (j < 12 && !rows[j][i])
      ++j;
    if (j == 12)
      continue;
    assert(n < 11);
    swap(rows[n], rows[j]);
    int t = inv[rows[n][i]];
    for (auto &v : rows[n])
      v = v * t % P;
    for (int h = 0; h < 12; h++)
      if (h != n && rows[h][i]) {
        int s = P - rows[h][i];
        for (int k = 0; k < M; k++)
          rows[h][k] = (rows[h][k] + s * rows[n][k]) % P;
      }
    piv[i] = true;
    pos[n++] = i;
  }
  assert(n == 11);
  // A basis of the right kernel has seven rows. Every maximal
  // minor below is a complementary pivot minor up to the same
  // nonzero row factor and signs depending on the column subset.
  int m = 0;
  for (int i = 0; i < M; i++)
    if (!piv[i]) {
      Row v = {};
      v[i] = 1;
      for (int j = 0; j < 11; j++)
        v[pos[j]] = (P - rows[j][i]) % P;
      ++m;
      for (int mask : by[m]) {
        int total = 0, s = 1;
        for (int r = mask; r; r &= r - 1, s = -s)
          total += s * v[__builtin_ctz(r)] * all[mask ^ (r & -r)];
        all[mask] = (total + 7 * P * P) % P;
      }
    }
  assert(m == 7);
  for (int j = 0; j < count7; j++)
    table[j][idx] = all[by[7][j]];
}
int add(int k) {
  auto v = table[k];
  for (int i = 0; i < N; i++) {
    int b = v[i] % P;
    if (!b)
      continue;
    int t = pivot[i];
    if (!t) {
      pivot[i] = rank0 + 1;
      auto &a = echelon[rank0++];
      for (int h = i; h < N; h++)
        a[h] = v[h] % P * inv[b] % P;
      return 1;
    }
    auto &a = echelon[t - 1];
    // The accumulator receives at most N updates of magnitude P^2.
    for (int h = i + 1; h < N; h++)
      v[h] += (P - b) * a[h];
  }
  return 0;
}
int main() {
  for (int i = 1; i < P; i++)
    for (int j = 1; j < P; j++)
      if (i * j % P == 1) {
        inv[i] = j;
        break;
      }
  assert(*min_element(inv + 1, inv + P));
  for (auto &h : plane)
    for (auto &b : h)
      for (auto &r : b)
        for (auto &i : r) {
          cin >> i;
          assert(cin && i >= 0 && i < P);
        }
  for (int mask = 0; mask < D; mask++) {
    int k = __builtin_popcount(mask);
    if (k <= 7)
      by[k].push_back(mask);
  }
  all[0] = 1;
  count7 = by[7].size();
  table.resize(count7);
  vector<int> order(count7);
  iota(order.begin(), order.end(), 0);
  unsigned seed = 23028;
  for (int i = count7 - 1; i > 0; i--) {
    seed = 1664525u * seed + 1013904223u;
    swap(order[i], order[seed % (i + 1)]);
  }
  vector<array<int, 3>> grid;
  for (int x = 0; x <= 5; x++)
    for (int y = 0; y <= 5 - x; y++)
      grid.push_back({1, x, y});
  for (int a = 0; a < 3; a++)
    for (int b = a + 1; b < 3; b++) {
      int idx = 0;
      for (auto x : grid)
        for (auto y : grid)
          eval(a, b, x, y, idx++);
      for (int stage = 0; stage < 3; stage++)
        for (int i = 0; i < M; i++)
          for (int j = i + 1; j < M; j++) {
            if ((i >= 13) + (j >= 13) != stage)
              continue;
            int skip = (1 << i) | (1 << j);
            rank0 = 0;
            fill(pivot, pivot + N, 0);
            int trials = 0;
            for (int k : order)
              if ((by[7][k] & skip) == skip) {
                trials++;
                add(k);
                if (rank0 == N)
                  break;
              }
            cout << a << " " << b << " " << i << " " << j << " " << rank0 << " "
                 << trials << endl;
          }
    }
}
