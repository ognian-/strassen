// Unit-weight Steiner DP for {0,p,q} and every possible fourth terminal.
// Backtrack all tied splits and shortest branches for the common-tree test.
#define XIX_TREES
#include "../eighteen/trees.cpp"
#include <set>
Dist dp[8];
void close(Dist &a) {
  vector<vector<int>> todo(64);
  for (int x = 0; x < N; x++) {
    assert(a[x] < 64);
    todo[a[x]].push_back(x);
  }
  for (int i = 0; i < 64; i++)
    for (int x : todo[i])
      if (a[x] == i)
        for (int y : g[x])
          if (a[y] > i + 1) {
            a[y] = i + 1;
            todo[i + 1].push_back(y);
          }
}
void price(int p, int q) {
  dp[1] = bfs(0);
  dp[2] = bfs(p);
  dp[4] = bfs(q);
  for (int s : {3, 5, 6, 7}) {
    dp[s].assign(N, 100);
    for (int a = (s - 1) & s; a; a = (a - 1) & s)
      if (a < (s ^ a)) {
        for (int x = 0; x < N; x++)
          dp[s][x] = min(dp[s][x], dp[a][x] + dp[s ^ a][x]);
      }
    close(dp[s]);
  }
}
set<pair<int, int>> choices;
vector<pair<int, int>> edges;
void visit(int x, int s, bool first) {
  if (!first && !choices.emplace(x, s).second)
    return;
  int cost = dp[s][x];
  if (!cost)
    return;
  bool found = false;
  for (int y : g[x])
    if (dp[s][y] + 1 == cost) {
      if (first)
        edges.emplace_back(x, y);
      visit(y, s, first);
      found = true;
      if (first)
        return;
    }
  for (int a = (s - 1) & s; a; a = (a - 1) & s)
    if (a < (s ^ a) && dp[a][x] + dp[s ^ a][x] == cost) {
      visit(x, a, first);
      visit(x, s ^ a, first);
      found = true;
      if (first)
        return;
    }
  assert(found);
}
#ifndef XXI_ROTATIONS
int main() {
  int mode, p, q;
  while (cin >> mode >> p >> q) {
    for (auto &a : g)
      a.clear();
    for (int i = 0, m; i < (mode > 1 ? mode : 30); i++) {
      cin >> m;
      for (int x = 0; x < N; x++)
        if (!(m & x) || (m & x) == m)
          g[x].push_back(norm(x ^ m));
    }
    for (auto &a : g) {
      sort(a.begin(), a.end());
      a.erase(unique(a.begin(), a.end()), a.end());
    }
    price(p, q);
    vector<int> targets;
    for (int x = 0; x < N; x++)
      if (__builtin_popcount(p ^ x) == 8 && __builtin_popcount(q ^ x) == 8)
        targets.push_back(x);
    assert(targets.size() == 2450);
    if (mode) {
      for (int x : targets)
        cout << dp[7][x] << " ";
      cout << "\n";
      continue;
    }
    Dist hops(N);
    for (int i = 0; i < int(g[0].size()); i++) {
      auto d = bfs(g[0][i]);
      for (int x : targets)
        if (1 + d[x] == dp[1][x])
          hops[x] |= 1 << i;
    }
    int shared = 0;
    map<pair<int, int>, vector<int>> groups;
    for (int x : targets)
      groups[{dp[1][x], hops[x]}].push_back(x);
    for (auto &[key, qs] : groups)
      if (qs.size() > 1) {
        for (int x : qs) {
          choices.clear();
          visit(x, 7, false);
          for (int y : qs)
            if (y > x && dp[7][x] == dp[7][y])
              for (int s = 1; s <= 7; s++)
                if (choices.count({y, s})) {
                  shared++;
                  break;
                }
        }
      }
    cout << shared << " ";
    for (int x : targets)
      cout << x << " " << dp[1][x] << " " << hops[x] << " " << dp[7][x] << " ";
    // Replay a fixed optimal tree, including a nontrivial ambiguous group.
    int v = targets[0];
    for (auto &[key, qs] : groups)
      if (qs.size() > 1) {
        v = qs.back();
        break;
      }
    edges.clear();
    visit(v, 7, true);
    assert(edges.size() == size_t(dp[7][v]));
    cout << v;
    for (auto [i, j] : edges)
      cout << " " << i << " " << j;
    cout << "\n";
  }
}
#endif
