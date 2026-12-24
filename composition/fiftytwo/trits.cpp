// Track isolated edges on both clocks. Clock partitions have at most six bins.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
struct Arc {
  int x, y, a, b;
};
struct Query {
  vector<Arc> r[2];
  bool ok(int *p, int *q) const {
    // At most six bins, with a separate offset for right vertices.
    int first[2][144], parent[2][144];
    for (int s = 0; s < 2; s++) {
      fill(first[s], first[s] + 144, -1);
      iota(parent[s], parent[s] + 144, 0);
    }
    auto root = [&](int s, int i) {
      while (parent[s][i] != i) {
        parent[s][i] = parent[s][parent[s][i]];
        i = parent[s][i];
      }
      return i;
    };
    for (int s = 0; s < 2; s++) {
      for (auto [x, y, a, b] : r[s]) {
        int i = x * 6 + p[a], j = 36 + 6 * y + q[b];
        for (auto [l, h] : {pair{i, j}, pair{j, i}}) {
          int &z = first[s][l];
          if (z == -1)
            z = h;
          else if (z != h)
            z = -2;
        }
        parent[s][root(s, i)] = root(s, j);
      }
    }
    for (int s = 0; s < 2; s++) {
      bool yes = false;
      for (int i = 0; i < 36; i++) {
        int j = first[s][i];
        if (j >= 0 && first[s][j] == i && first[1 - s][i] != -1 &&
            first[1 - s][j] != -1 && root(1 - s, i) != root(1 - s, j)) {
          yes = true;
          break;
        }
      }
      if (!yes)
        return false;
    }
    return true;
  }
};
int main() {
  int n, m;
  cin >> n >> m;
  vector<pair<int, int>> cuts(n);
  for (auto &[s, t] : cuts)
    cin >> s >> t;
  vector<Query> queries(m);
  for (auto &Q : queries)
    for (auto &R : Q.r) {
      int l;
      cin >> l;
      R.resize(l);
      for (auto &[x, y, a, b] : R) {
        cin >> x >> y >> a >> b;
        assert(x < 6 && y < 18 && a < 32 && b < 32);
      }
    }
  for (int j = 0; j < m; j++) {
    vector<int> v;
    int f[2][32]{};
    auto loop = [&](auto &&self, int a, int rem) -> void {
      if (!rem) {
        if (queries[j].ok(f[0], f[1])) {
          cout << j << " " << v.size();
          for (int k : v)
            cout << " " << k;
          cout << "\n";
        }
        return;
      }
      for (int k = a; k <= n - rem; k++) {
        auto [s, t] = cuts[k];
        v.push_back(k);
        for (int u = t + 1; u < 32; u++)
          f[s][u]++;
        self(self, k + 1, rem - 1);
        for (int u = t + 1; u < 32; u++)
          f[s][u]--;
        v.pop_back();
      }
    };
    for (int k = 0; k <= 4; k++)
      loop(loop, 0, k);
  }
}
