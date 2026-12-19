// Two free 18,17 positions. Scan the estimated integer price at all boxes.
#include <array>
#include <atomic>
#include <cassert>
#include <iostream>
#include <thread>
#include <vector>
using namespace std;
using Z = __int128_t;
using Poly = array<long long, 30>;
vector<pair<int, int>> fixedTypes;
Poly extend(const Poly &p, int c, int r) {
  Poly v = p;
  for (int j = 1; j < 30; j++)
    v[j] += (r - 1) * p[j - 1] + (j > 1 ? (c - r) * p[j - 2] : 0);
  return v;
}
thread_local long long tried = 0;
thread_local vector<int> path;
thread_local vector<int> winner;
#ifndef HETERO_WIRES
bool scan(int n, int start, Poly p, long long size) {
  if (int(path.size()) < n - 2) {
    for (int i = start; i < int(fixedTypes.size()); i++) {
      auto [c, r] = fixedTypes[i];
      path.push_back(i);
      if (scan(n, i, extend(p, c, r), size * c))
        return true;
      path.pop_back();
    }
    return false;
  }
  tried++;
  auto ceil = [](long long x, long long y) { return (x - 1) / y + 1; };
  for (int k = 2; k < 2 * n; k++) {
    long long left = k > 2 ? p[k - 3] : 0;
    if (p[k - 1] >= p[k - 2] ||
        p[k] - p[k - 1] + 16 * (p[k - 1] - p[k - 2]) + p[k - 2] - left <= 0)
      continue;
    long long c = 0;
    for (int i = 0; i <= k - 2; i++)
      c += p[i];
    auto b = 18 * c + p[k - 1] - p[k - 2];
    auto a =
        18 * b + p[k] - p[k - 1] + 16 * (p[k - 1] - p[k - 2]) + p[k - 2] - left;
    if (Z(ceil(size * 324, a)) * b >= Z(size) * 18)
      continue;
    for (int x = 1; x <= 9; x++)
      for (int y = x; y <= 9; y++) {
        auto s =
            max(ceil(size * (18 + x) * 18, a + x * b),
                ceil(size * (18 + x) * (18 + y), a + (x + y) * b + x * y * c));
        s = max(
            s, max(ceil(size * 324, a), ceil(size * (18 + y) * 18, a + y * b)));
        if (Z(size) * (324 + 18 * (x + y)) > Z(s) * (a + (x + y) * b)) {
          if (winner.empty()) {
            winner = {k, x, y};
            winner.insert(winner.end(), path.begin(), path.end());
          }
        }
      }
  }
  return false;
}
int main() {
  int c, r;
  while (cin >> c >> r)
    fixedTypes.emplace_back(c, r);
  cout << "2 1\n"; // also checked by the empty product below
  if (scan(2, 0, Poly{1}, 1) || !winner.empty())
    return 2;
  for (int n = 3; n <= 12; n++) {
    int m = fixedTypes.size();
    vector<long long> counts(m);
    vector<vector<int>> winners(m);
    atomic<int> task{0};
    vector<thread> pool;
    for (int h = 0; h < 8; h++)
      pool.emplace_back([&] {
        while (true) {
          int i = task++;
          if (i >= m)
            return;
          auto [c, r] = fixedTypes[i];
          tried = 0;
          winner.clear();
          path = {i};
          scan(n, i, extend(Poly{1}, c, r), c);
          counts[i] = tried;
          winners[i] = winner;
        }
      });
    for (auto &t : pool)
      t.join();
    long long total = 0;
    for (auto x : counts)
      total += x;
    cout << n << " " << total;
    for (auto &v : winners)
      if (!v.empty()) {
        for (auto x : v)
          cout << " " << x;
        break;
      }
    cout << "\n" << flush;
  }
}
#endif
