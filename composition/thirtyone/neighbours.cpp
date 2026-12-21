// Input in archive order. Never use a held-out depth for normalization.
// Squared integer distances, then original row order, break ties exactly.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <limits>
#include <utility>
#include <vector>

using namespace std;
using Row = vector<long long>;

int main() {
  int n, m;
  while (cin >> n >> m) {
    vector<int> depth(n);
    vector<Row> values(n, Row(m));
    for (int i = 0; i < n; ++i) {
      cin >> depth[i];
      for (auto &x : values[i]) {
        cin >> x;
        assert(x >= 0 && x < 100000 && m < 500);
      }
    }
    for (int split = 0; split < 3; ++split) {
      Row lo(m, numeric_limits<long long>::max()), hi(m), scale(m);
      vector<int> train, test;
      for (int j = 0; j < n; ++j) {
        if (depth[j] % 3 == split) {
          test.push_back(j);
          continue;
        }
        train.push_back(j);
        for (int k = 0; k < m; ++k) {
          lo[k] = min(lo[k], values[j][k]);
          hi[k] = max(hi[k], values[j][k]);
        }
      }
      assert(train.size() >= 5);
      for (int k = 0; k < m; ++k)
        scale[k] = max(1LL, hi[k] - lo[k]);
      for (int i : test) {
        vector<pair<long long, int>> rank;
        for (int j : train) {
          long long sum = 0;
          for (int k = 0; k < m; ++k) {
            auto v = 1000 * abs(values[i][k] - values[j][k]) / scale[k];
            sum += v * v;
          }
          rank.emplace_back(sum, j);
        }
        partial_sort(rank.begin(), rank.begin() + 5, rank.end());
        cout << i;
        for (int k = 0; k < 5; ++k)
          cout << ' ' << rank[k].second;
        cout << '\n';
      }
    }
  }
}
