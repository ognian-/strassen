// Lower bound for each group by collapsing the complement of an open region.
#include <algorithm>
#include <cassert>
#include <functional>
#include <iostream>
#include <queue>
#include <utility>
#include <vector>
using Graph = std::vector<std::vector<int>>;
std::vector<int> distances(const Graph &g, int s) {
  std::vector<int> d(g.size(), -1);
  std::queue<int> q;
  q.push(s);
  d[s] = 0;
  while (!q.empty()) {
    int v = q.front();
    q.pop();
    for (int u : g[v])
      if (d[u] < 0) {
        d[u] = 1 + d[v];
        q.push(u);
      }
  }
  return d;
}
using Path = std::vector<std::pair<int, int>>;
int price(const Graph &g, const std::vector<int> &ts, Path *path = nullptr) {
  int n = g.size(), q = 1 << ts.size();
  std::vector<std::vector<int>> dp(q, std::vector<int>(n, 100));
  for (int m = 1; m < q; m++) {
    auto &v = dp[m];
    if (!(m & (m - 1))) {
      v = distances(g, ts[__builtin_ctz(m)]);
      continue;
    }
    for (int a = (m - 1) & m; a; a = (a - 1) & m) {
      int b = m ^ a;
      if (a > b)
        continue;
      for (int x = 0; x < n; x++)
        v[x] = std::min(v[x], dp[a][x] + dp[b][x]);
    }
    std::vector<int> layers[101];
    for (int x = 0; x < n; x++) {
      assert(v[x] >= 0 && v[x] < 100);
      layers[v[x]].push_back(x);
    }
    for (int j = 0; j < 100; j++)
      for (int x : layers[j])
        if (v[x] == j)
          for (int y : g[x])
            if (v[y] > j + 1) {
              v[y] = j + 1;
              layers[j + 1].push_back(y);
            }
  }
  if (path) {
    // Match either a propagation step or a terminal-subset split.
    // Once the recurrence reaches a singleton at its terminal, stop.
    std::function<void(int, int)> trace = [&](int m, int x) {
      if (!dp[m][x]) {
        assert(!(m & (m - 1)) && x == ts[__builtin_ctz(m)]);
        return;
      }
      for (int v : g[x])
        if (dp[m][x] == 1 + dp[m][v]) {
          path->emplace_back(x, v);
          trace(m, v);
          return;
        }
      for (int a = (m - 1) & m; a; a = (a - 1) & m) {
        int b = m ^ a;
        if (dp[m][x] == dp[a][x] + dp[b][x]) {
          trace(a, x);
          trace(b, x);
          return;
        }
      }
      assert(false);
    };
    trace(q - 1, 0);
  }
  return dp.back()[0];
}
#ifndef COMPOSITION_REGIONS_LIBRARY
int main() {
  int y, n;
  std::cin >> y >> n;
  const int N = 32768;
  Graph g(N);
  auto norm = [y](int x) {
    if (x >= 32768)
      x ^= 65535;
    return x == y ? 0 : x;
  };
  for (int i = 0; i < n; i++) {
    int m, s;
    std::cin >> m >> s;
    for (int x = 0; x < N; x++)
      if ((x & m) == s || (x & m) == (m ^ s))
        g[norm(x)].push_back(norm(x ^ m));
  }
  // Remove the unused index after contracting the second centre into 0.
  // Leave the relative state indices unchanged for the regional proof.
  Graph full = g;
  assert(y && full[y].empty());
  full[y] = full.back();
  full.pop_back();
  for (auto &row : full)
    for (auto &v : row)
      if (v == N - 1)
        v = y;
  auto restore = [y](int x) { return x == y ? N - 1 : x; };
  int z;
  auto radius = distances(g, 0);
  while (std::cin >> z) {
    std::vector<int> owner(N, -1);
    std::cout << z;
    for (int block = 0; block < 2; block++) {
      std::vector<int> ids(N), ts;
      std::vector<int> real;
      int count = 1;
      for (int i = 0; i < 8; i++) {
        int t;
        std::cin >> t;
        real.push_back(t == N - 1 ? y : t);
        auto d = distances(g, t);
        for (int x = 0; x < N; x++)
          if (d[x] >= 0 && d[x] < radius[t] && !ids[x]) {
            assert(owner[x] == -1);
            owner[x] = block;
            ids[x] = count++;
          }
        assert(ids[t]);
        ts.push_back(ids[t]);
      }
      assert(!ids[0]);
      Graph local(count);
      for (int x = 0; x < N; x++)
        if (ids[x])
          for (int v : g[x]) {
            assert(owner[v] == -1 || owner[v] == block);
            local[ids[x]].push_back(ids[v]);
            if (!ids[v])
              local[0].push_back(ids[x]);
          }
      int lower = price(local, ts);
      Path path;
      int upper = price(full, real, &path);
      assert((int)path.size() == upper && lower == upper);
      std::cout << " " << count - 1 << " " << lower;
      for (auto [x, v] : path)
        std::cout << " " << restore(x) << " " << restore(v);
    }
    std::cout << "\n";
  }
}
#endif
