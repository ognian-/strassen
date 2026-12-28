// Distances on the actual line. No symmetry reduction.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>

using namespace std;

using Key = uint64_t;
struct Order {
  Key p;
  int level;
  array<int, 13> edge;
  Key visible;
};

int main() {
  int m, cap, count;
  cin >> m >> cap >> count;
  int n = 2 * m;
  assert(count <= 63 && n <= 14);
  vector<int> code(1 << n);
  for (auto &x : code)
    cin >> x;
  Key start = 0;
  for (int j = 0; j < n; j++)
    start |= Key(j) << (4 * j);
  unordered_map<Key, int> ids{{start, 0}};
  vector<Order> a{{start, 0, {}, 0}};
  for (int i = 0; i < int(a.size()); i++) {
    auto p = a[i].p;
    const auto at = [p](int j) { return int((p >> (4 * j)) & 15); };
    for (int k = 0; k < m; k++) {
      int w = 0;
      for (int j = k; j < k + m; j++)
        w |= 1 << at(j);
      if (code[w])
        a[i].visible |= Key(1) << (code[w] - 1);
    }
    for (int k = 0; k < n - 1; k++) {
      int h = a[i].level + (at(k) < at(k + 1) ? 1 : -1);
      if (h > cap) {
        a[i].edge[k] = -1;
        continue;
      }
      Key x = at(k) ^ at(k + 1);
      Key q = p ^ (x << (4 * k)) ^ (x << (4 * k + 4));
      int v = ids.try_emplace(q, int(a.size())).first->second;
      if (v == int(a.size()))
        a.push_back({q, h, {}, 0});
      assert(a[v].level == h);
      a[i].edge[k] = v;
    }
  }
  cout << a.size() << endl;
  // Seed the wave by the shortest price to every real occurrence.
  // An edge index encodes the inverse transposition too.
  vector<vector<pair<int, string>>> best(
      count * 2, vector<pair<int, string>>(count, {999, ""}));
  for (int c = 0; c < count; c++) {
    int b = 3 * cap;
    vector<vector<int>> queue(b + 1);
    vector<int> dist(a.size(), 999), parent(a.size(), -1);
    for (int i = 0; i < int(a.size()); i++)
      if (a[i].visible >> c & 1) {
        dist[i] = a[i].level;
        queue[dist[i]].push_back(i);
      }
    for (int t = 0; t <= b; t++)
      for (int u : queue[t]) {
        if (dist[u] != t)
          continue;
        for (Key z = a[u].visible; z; z &= z - 1) {
          int j = __builtin_ctzll(z);
          if (c == j)
            continue;
          for (int close = 0; close < 2; close++) {
            auto &y = best[2 * min(c, j) + close][max(c, j)];
            int cost = t + close * a[u].level;
            if (cost >= y.first)
              continue;
            string word;
            bool seed = false;
            for (int k = u; k;) {
              int s = seed ? -1 : parent[k];
              if (s == -1) {
                seed = true;
                s = 0;
                while (a[k].edge[s] < 0 || a[a[k].edge[s]].level > a[k].level)
                  s++;
                assert(s < n - 1);
              }
              word += char('a' + s);
              k = a[k].edge[s];
            }
            reverse(word.begin(), word.end());
            if (close)
              for (int k = u; k;) {
                int s = 0;
                while (a[k].edge[s] < 0 || a[a[k].edge[s]].level > a[k].level)
                  s++;
                word += char('a' + s);
                k = a[k].edge[s];
              }
            assert(int(word.size()) == cost);
            y = {cost, word};
          }
        }
        if (t == b)
          continue;
        for (int s = 0; s < n - 1; s++) {
          int v = a[u].edge[s];
          if (v >= 0 && dist[v] > t + 1) {
            parent[v] = s;
            dist[v] = t + 1;
            queue[t + 1].push_back(v);
          }
        }
      }
  }
  for (int i = 0; i < count; i++)
    for (int j = i + 1; j < count; j++) {
      assert(best[2 * i + 1][j].first <= 4 * cap);
      cout << i + 1 << " " << j + 1 << " " << best[2 * i][j].second << " "
           << best[2 * i + 1][j].second << "\n";
    }
}
