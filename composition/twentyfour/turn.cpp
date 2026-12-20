// Exact cyclic price via the two paths between opposite corners.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using Line = vector<int>;
using Menu = vector<Line>;
using Tab = vector<vector<unsigned char>>;
Tab distanceTable(const Menu &a, const Menu &b, int n, int k) {
  vector<vector<int>> hits(n);
  for (int j = 0; j < int(b.size()); j++)
    for (int x : b[j])
      hits[x].push_back(j);
  Tab t;
  for (auto &r : a) {
    vector<unsigned char> row(b.size(), k);
    for (int x : r)
      for (int j : hits[x])
        row[j]--;
    t.push_back(move(row));
  }
  return t;
}
int main() {
  int n, k;
  while (cin >> n >> k) {
    Menu g[4];
    for (auto &p : g) {
      int m;
      cin >> m;
      p.resize(m, Line(k));
      for (auto &r : p)
        for (auto &u : r)
          cin >> u;
    }
    auto cross = distanceTable(g[1], g[3], n, k);
    auto a = distanceTable(g[1], g[0], n, k),
         b = distanceTable(g[3], g[0], n, k);
    auto c = distanceTable(g[1], g[2], n, k),
         e = distanceTable(g[3], g[2], n, k);
    int best = 4 * k;
    vector<array<int, 4>> paths;
    map<Line, int> ids;
    vector<Line> ties;
    auto id = [&](Line &key) {
      auto [it, new0] = ids.try_emplace(key, ids.size());
      if (new0)
        ties.push_back(key);
      return it->second;
    };
    long long visits = 0;
    for (int d = 0; 2 * d <= best; d++)
      for (int i = 0; i < int(g[1].size()); i++)
        for (int j = 0; j < int(g[3].size()); j++)
          if (cross[i][j] == d) {
            ++visits;
            auto opt = [&](const Tab &u, const Tab &v, Line *out) {
              unsigned char r = 2 * k;
              const auto &x = u[i], &y = v[j];
              for (int h = 0; h < int(x.size()); ++h)
                r = min<unsigned char>(r, x[h] + y[h]);
              if (out)
                for (int h = 0; h < int(x.size()); ++h)
                  if (x[h] + y[h] == r)
                    out->push_back(h);
              assert(r >= d);
              return r;
            };
            Line xs, ys;
            int p = opt(c, e, nullptr);
            if (p + d > best)
              continue;
            int q = opt(a, b, nullptr);
            if (p + q > best)
              continue;
            if (p + q < best) {
              best = p + q;
              paths.clear();
              ids.clear();
              ties.clear();
            }
            opt(a, b, &xs);
            opt(c, e, &ys);
            paths.push_back({id(xs), i, id(ys), j});
          }
    assert(!paths.empty());
    long long total = 0;
    vector<long long> weight[4], share[2];
    for (int h = 0; h < 4; h++)
      weight[h].resize(g[h].size());
    for (auto &t : share)
      t.resize(ties.size());
    for (auto [x, i, y, j] : paths) {
      long long u = ties[x].size(), v = ties[y].size();
      weight[1][i] += u * v;
      weight[3][j] += u * v;
      share[0][x] += v;
      share[1][y] += u;
      total += u * v;
    }
    for (int h = 0; h < 2; h++)
      for (int z = 0; z < int(ties.size()); z++)
        for (int x : ties[z])
          weight[2 * h][x] += share[h][z];
    auto [x, i, y, j] = paths[0];
    cout << best << " " << visits << " " << paths.size() << " " << total << " "
         << ties[x][0] << " " << i << " " << ties[y][0] << " " << j << "\n";
    for (auto &w : weight) {
      for (auto x : w)
        cout << x << " ";
      cout << "\n";
    }
  }
}
