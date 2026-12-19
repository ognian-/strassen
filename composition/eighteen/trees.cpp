// Two requested rows of a 16-leaf signed and permuted Walsh matrix.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
constexpr int N = 32768;
int norm(int x) { return min(x, 65535 ^ x); }
using Dist = vector<int>;
vector<int> g[N];
Dist bfs(int a) {
  Dist d(N, -1), q = {a};
  d[a] = 0;
  for (int k = 0; k < int(q.size()); k++) {
    int x = q[k];
    for (int y : g[x]) {
      if (d[y] < 0) {
        d[y] = d[x] + 1;
        q.push_back(y);
      }
    }
  }
  assert(q.size() == N);
  return d;
}
#ifndef XIX_TREES
int main() {
  int h, p;
  while (cin >> h >> p) {
    for (auto &a : g)
      a.clear();
    for (int i = 0, m; i < 30; i++) {
      cin >> m;
      for (int x = 0; x < N; x++)
        if (!(m & x) || (m & x) == m)
          g[x].push_back(norm(x ^ m));
    }
    for (auto &a : g) {
      sort(a.begin(), a.end());
      a.erase(unique(a.begin(), a.end()), a.end());
    }
    auto a = bfs(0), b = bfs(p);
    Dist first(N);
    for (int j = 0; j < int(g[0].size()); j++) {
      auto c = bfs(g[0][j]);
      for (int x = 0; x < N; x++)
        if (c[x] + 1 == a[x])
          first[x] |= 1 << j;
    }
    map<pair<int, int>, vector<int>> groups;
    for (int x = 0; x < N; x++)
      if (__builtin_popcount(x ^ p) == 8)
        groups[{a[x], first[x]}].push_back(x);
    int repeated = 0, sampled = 0, largest = 0;
    for (auto &[key, qs] : groups) {
      int n = qs.size();
      largest = max(largest, n);
      if (n < 2)
        continue;
      repeated++;
      if (n > 8 || sampled >= 32)
        continue;
      sampled++;
      vector<Dist> ds;
      vector<int> cost;
      for (int q : qs) {
        ds.push_back(bfs(q));
        int best = 100;
        for (int i = 0; i < N; i++)
          best = min(best, a[i] + b[i] + ds.back()[i]);
        cost.push_back(best);
      }
      cout << h << " " << p << " " << key.first << " " << key.second << " "
           << n;
      for (int i = 0; i < n; i++)
        cout << " " << qs[i] << " " << cost[i];
      for (int i = 0; i < n; i++)
        for (int j = 0; j < i; j++) {
          bool ok = false;
          if (cost[i] == cost[j]) {
            for (int x = 0; x < N && !ok; x++) {
              if (a[x] + b[x] + ds[i][x] != cost[i])
                continue;
              int z = ds[j][x];
              ok = (z + a[qs[j]] == a[x] || z + b[qs[j]] == b[x] ||
                    z + ds[i][qs[j]] == ds[i][x]);
            }
          }
          cout << " " << ok;
        }
      cout << "\n";
    }
    cout << h << " " << p << " -1 " << groups.size() << " " << repeated << " "
         << largest << " " << sampled << "\n";
  }
}
#endif
