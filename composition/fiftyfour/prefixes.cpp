// Maximal independent classes, all full tree shapes, all relabelled priors.
// Read 15 signed trades then rows of contracted graphs. Output intervals
// are formed exactly in the Python checker from attainable affine lines.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <set>
#include <vector>

using namespace std;
namespace {
using Mask = unsigned;
struct Item {
  Mask positions;
  Mask raw;
};
using Trade = array<int, 20>;
Trade trades[15];
struct Score {
  int u;
  int trade;
  array<Mask, 8> cells;
  array<int, 8> depth;
};
using Profile = Score[8][29];
#ifdef LIV_FIXED
Score fixed_costs[31];
int target;
#else
Profile table[9];
int cap[9][8];
#endif
Mask adj[20], raw[20];
vector<Item> choices[1 << 20];
vector<Mask> used;
set<array<int, 8>> depths[9];
array<Mask, 8> classes;
int sizes[8];
signed char diffs[8][16];
uint64_t total[9];
void trees() {
  depths[1].insert(array<int, 8>{});
  for (int k = 1; k < 8; ++k)
    for (auto q : depths[k])
      for (int i = 0; i < k; ++i) {
        auto r = q;
        r[k] = ++r[i];
        for (int a = 0; a < k; ++a)
          for (int b = a + 1; b <= k; ++b)
            if (r[a] > r[b])
              swap(r[a], r[b]);
        depths[k + 1].insert(r);
      }
}
void maximal(Mask chosen, Mask messages, Mask next, Mask excluded,
             vector<Item> &cell) {
  if (!next && !excluded) {
    cell.push_back({chosen, messages});
    return;
  }
  int pivot = countr_zero(next | excluded);
  for (Mask t = next & ~adj[pivot]; t; t &= t - 1) {
    int i = countr_zero(t);
    Mask b = 1u << i;
    maximal(chosen | b, messages | raw[i], next & adj[i], excluded & adj[i],
            cell);
    next ^= b;
    excluded |= b;
  }
}
void record(int k) {
  assert(k >= 1 && k <= 8);
  total[k]++;
  for (const auto &d : depths[k]) {
    int h = d[k - 1], U = 0;
    for (int i = 0; i < k; i++)
      U += d[i] * sizes[i];
    int spread = 4 * (h - d[0]);
#ifdef LIV_FIXED
    if (2 * U - spread > target)
      continue;
#else
    if (cap[k][h] + spread < U)
      continue;
#endif
    int values[16] = {};
    for (int i = 0; i < k; i++) {
      int f = d[i] - h;
      if (f)
        for (int j = 0; j < 16; ++j)
          values[j] += diffs[i][j] * f;
    }
#ifdef LIV_FIXED
    bool improved = false;
    for (int j = 0; j < 31; ++j) {
      int val = 2 * U + (j < 16 ? values[j] : -values[j - 16]);
      if (val < fixed_costs[j].u) {
        fixed_costs[j] = {val, k, classes, d};
        improved = true;
      }
    }
    if (improved) {
      target = 0;
      for (auto &c : fixed_costs)
        target = max(target, c.u);
    }
#else
    int t = 1, c = 0;
    for (int j = 0; j < 15; ++j)
      if (abs(values[j]) > c) {
        c = abs(values[j]);
        t = (values[j] > 0 ? -1 : 1) * (j + 1);
      }
    assert(c <= spread);
    if (U < table[k][h][c].u) {
      table[k][h][c] = {U, t, classes, d};
      // A running uniform upper bound supplies only a safe prune.
      cap[k][h] = min(cap[k][h], U);
    }
#endif
  }
}
void visit(Mask rest, int k) {
  if (!rest)
    return record(k);
  assert(k < 8);
  if (choices[rest].empty()) {
    used.push_back(rest);
    maximal(0, 0, rest, 0, choices[rest]);
  }
  for (auto [cell, group] : choices[rest]) {
    classes[k] = group;
    sizes[k] = popcount(group);
    if (popcount(rest) != popcount(cell)) {
      fill(diffs[k], diffs[k] + 16, 0);
      for (Mask q = group; q; q &= q - 1) {
        int bit = countr_zero(q);
        for (int j = 0; j < 15; j++)
          diffs[k][j] += trades[j][bit];
      }
    }
    visit(rest ^ cell, k + 1);
  }
}
} // namespace
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  trees();
  for (auto &row : trades)
    for (int &x : row)
      cin >> x;
  int n;
  while (cin >> n) {
    for (int i = 0; i < n; ++i) {
      Mask f;
      cin >> f >> raw[i];
      adj[i] = ~(f | (1u << i));
    }
#ifdef LIV_FIXED
    target = 10000;
    for (auto &x : fixed_costs)
      x.u = target;
#else
    for (auto &row : cap)
      fill(begin(row), end(row), 10000);
    for (auto &item : table)
      for (auto &sub : item)
        for (auto &x : sub)
          x.u = 10000;
#endif
    fill(begin(total), end(total), 0);
    visit((1u << n) - 1, 0);
    cout << "G " << used.size();
    for (int i = 1; i <= 8; ++i)
      cout << " " << total[i];
    cout << "\n";
#ifdef LIV_FIXED
    for (auto &v : fixed_costs) {
      cout << v.u;
      for (int j = 0; j < v.trade; j++)
        cout << " " << v.cells[j] << " " << v.depth[j];
      cout << "\n";
    }
#else
    for (int k = 1; k <= 8; ++k)
      for (int h = 0; h < 8; ++h)
        for (int c = 0; c <= 28; ++c) {
          auto &r = table[k][h][c];
          if (r.u == 10000)
            continue;
          bool keep = true;
          for (int e = 0; e <= h; ++e)
            for (int t = 0; t <= 28; ++t) {
              int v = table[k][e][t].u;
              if (v <= r.u && v - t <= r.u - c && (e < h || v < r.u || t > c))
                keep = false;
            }
          if (!keep)
            continue;
          cout << h << " " << r.u << " " << c << " " << r.trade;
          for (int j = 0; j < k; j++)
            cout << " " << r.cells[j] << " " << r.depth[j];
          cout << "\n";
        }
#endif
    for (Mask r : used)
      choices[r].clear();
    used.clear();
  }
}
