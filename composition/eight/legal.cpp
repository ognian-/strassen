// Eight-point threshold solver. A state bit in a 128-bit set denotes a
// half-integral sign vector up to complement. Contract the two initial states.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using Set = __uint128_t;
Set bit(int j) { return Set(1) << j; }
int first(Set s) {
  assert(s);
  return (uint64_t)s ? __builtin_ctzll(s) : 64 + __builtin_ctzll(s >> 64);
}
int size(Set s) {
  return __builtin_popcountll(s) + __builtin_popcountll(s >> 64);
}
int norm(int x) { return x < 128 ? x : x ^ 255; }
struct Graph {
  Set adj[128] = {};
  int d[128][128];
  void edge(int a, int b) {
    if (a != b) {
      adj[a] |= bit(b);
      adj[b] |= bit(a);
    }
  }
  Set expand(Set s) const {
    Set out = 0;
    for (; s; s &= s - 1)
      out |= adj[first(s)];
    return out;
  }
  void distances(int skip) {
    for (int s = 0; s < 128; s++) {
      if (skip && s == skip)
        continue;
      Set seen = 0, layer = bit(s);
      for (int k = 0; layer; k++) {
        for (Set v = layer; v; v &= v - 1)
          d[s][first(v)] = k;
        seen |= layer;
        layer = expand(layer) & ~seen;
      }
      assert(size(seen) == 128 - bool(skip));
    }
  }
  // With at most h extra vertices, connect every component of the induced
  // graph. A smallest frontier must contribute a vertex to any completion.
  bool connect(Set s, int h) const {
    Set frontier = ~Set(0);
    for (Set rest = s; rest;) {
      Set component = bit(first(rest)), layer = component, near = 0;
      while (layer) {
        near |= expand(layer);
        layer = near & s & ~component;
        component |= layer;
      }
      if (component == s)
        return true;
      if (!h)
        return false;
      if (size(near & ~s) < size(frontier))
        frontier = near & ~s;
      rest &= ~component;
    }
    for (; frontier; frontier &= frontier - 1)
      if (connect(s | bit(first(frontier)), h - 1))
        return true;
    return false;
  }
  // Delete each possible start of a doubled-tree tour. Force a first
  // edge, and record pairs which must be shortest in the execution tree.
  int decide(Set s, int budget, int skip) const {
    int m = size(s);
    if (m - 1 > budget)
      return 0;
    int x[9], n = 0;
    for (Set t = s; t; t &= t - 1)
      x[n++] = first(t);
    bool tight[9][9] = {};
    for (int i = 0; i < n; i++) {
      int cost[9], lo = 100, second = 100, who = -1;
      for (int j = 0; j < n; j++) {
        cost[j] = 100;
        if (j == i)
          continue;
        int v = d[x[i]][x[j]];
        if (v < lo) {
          second = lo;
          lo = v;
          who = j;
        } else
          second = std::min(second, v);
      }
      int mst = 0;
      cost[who] = 0;
      for (int k = 1; k < n; k++) {
        int next = -1;
        for (int j = 0; j < n; j++)
          if (j != i && cost[j] >= 0 && (next < 0 || cost[j] < cost[next]))
            next = j;
        mst += cost[next];
        cost[next] = -1;
        for (int j = 0; j < n; j++)
          cost[j] = std::min(cost[j], d[x[next]][x[j]]);
      }
      for (int j = 0; j < n; j++)
        if (j != i) {
          int bound = mst + d[x[i]][x[j]] + (j == who ? second : lo);
          if (bound > 2 * budget)
            return 1;
          if (bound == 2 * budget)
            tight[i][j] = tight[j][i] = true;
        }
    }
    for (int i = 0; i < n; i++)
      for (int j = 0; j < i; j++)
        if (tight[i][j])
          for (int k = 0; k < j; k++)
            if (tight[i][k] && tight[j][k]) {
              int a = x[i], b = x[j], c = x[k],
                  per = d[a][b] + d[a][c] + d[b][c];
              bool ok = false;
              if (!(per % 2))
                for (int v = 0; v < 128 && !ok; v++)
                  if (!skip || v != skip)
                    ok = 2 * (d[a][v] + d[b][v] + d[c][v]) == per;
              if (!ok)
                return 2;
            }
    return connect(s, budget - m + 1) ? 4 : 3;
  }

  // Exact costs for the fixed-margin panels. Dynamic programming over
  // terminal subsets with shortest-path propagation in integer buckets.
  int price(Set targets) const {
    int n = size(targets), full = (1 << n) - 1;
    int dp[256][128];
    for (int mask = 1; mask <= full; mask++) {
      int *row = dp[mask];
      std::fill(row, row + 128, 99);
      if (!(mask & (mask - 1))) {
        int v = first(targets);
        targets &= targets - 1;
        row[v] = 0;
      } else {
        for (int t = (mask - 1) & mask; t; t = (t - 1) & mask) {
          int u = mask ^ t;
          if (t > u)
            continue;
          for (int i = 0; i < 128; i++)
            row[i] = std::min(row[i], dp[t][i] + dp[u][i]);
        }
      }
      Set queue[100] = {};
      for (int i = 0; i < 128; i++)
        queue[row[i]] |= bit(i);
      Set done = 0;
      for (int j = 0; j < 99; j++) {
        Set fresh = queue[j] & ~done;
        for (Set t = fresh; t; t &= t - 1)
          row[first(t)] = j;
        done |= fresh;
        queue[j + 1] |= expand(fresh) & ~done;
      }
    }
    return dp[full][0];
  }
};
int main() {
  std::array<Set, 480> placements{};
  for (auto &s : placements)
    for (int j = 0; j < 8; j++) {
      int x;
      if (!(std::cin >> x))
        return 1;
      s |= bit(x);
    }
  int id, skip, build, panel, m;
  while (std::cin >> id >> skip >> build >> panel >> m) {
    Graph g;
    for (int i = 0; i < m; i++) {
      int mask, pattern;
      std::cin >> mask >> pattern;
      for (int x = 0; x < 128; x++)
        if ((mask & x) == pattern || (mask & x) == (pattern ^ mask)) {
          int y = norm(x ^ mask);
          g.edge(x == skip ? 0 : x, y == skip ? 0 : y);
        }
    }
    g.distances(skip);
    int counts[5] = {}, ties = 0;
    std::vector<int> prices;
    for (int j = 0; j < 480; j++) {
      Set s = placements[j] | 1;
      if (skip)
        s &= ~bit(skip);
      int r = g.decide(s, 19 - build, skip);
      counts[r]++;
      int second = g.decide(s, 20 - build, skip);
      if (second == 4) {
        ++ties;
        std::cout << "match " << id << " " << j << "\n";
      }
      if (r == 4)
        std::cout << "hit " << id << " " << j << "\n";
      if (panel) {
        int price = build + g.price(s & ~Set(1));
        assert((price <= 19) == (r == 4));
        assert((price <= 20) == (second == 4));
        prices.push_back(price);
      }
    }
    std::cout << id;
    std::cout << " " << ties;
    for (int x : counts)
      std::cout << " " << x;
    for (int x : prices)
      std::cout << " " << x;
    std::cout << "\n";
  }
}
