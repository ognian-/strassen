// Paid leading binary digits of independently normalized aggregate readings.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <cstdio>
#include <numeric>
#include <utility>
#include <vector>
using namespace std;
using U = unsigned long long;
int main() {
  int n, q;
  if (scanf("%d%d", &n, &q) != 2 || n < 2 || q < 1)
    return 1;
  vector<vector<U>> a(q, vector<U>(n));
  vector<vector<int>> order(q, vector<int>(n));
  for (int i = 0; i < q; ++i) {
    for (U &v : a[i])
      if (scanf("%llu", &v) != 1 || (v >> 52))
        return 1;
    auto &p = order[i];
    iota(p.begin(), p.end(), 0);
    sort(p.begin(), p.end(), [&](int u, int v) { return a[i][u] < a[i][v]; });
  }
  vector<int> cls(n), last(n);
  for (int i = 0; i < q; ++i) {
    auto &p = order[i];
    vector<int> best(q, 200);
    vector<vector<int>> ties(q);
    int prior = 0;
    for (int b = 0; b <= 52; ++b) {
      int m = 1;
      cls[p[0]] = 0;
      for (int t = 1; t < n; ++t) {
        if ((a[i][p[t - 1]] ^ a[i][p[t]]) >> (52 - b))
          ++m;
        cls[p[t]] = m - 1;
      }
      if (m == prior)
        continue;
      prior = m;
      if (m == n) {
        best[i] = b;
        ties[i].push_back(b);
        break;
      }
      if (b == 0)
        continue;
      for (int j = i + 1; j < q; ++j) {
        if (b >= best[j])
          continue;
        fill_n(last.begin(), m, -1);
        int need = 0;
        for (int v : order[j]) {
          int &u = last[cls[v]];
          if (u >= 0) {
            U w = a[j][u] ^ a[j][v];
            need = max(need, w ? 53 - int(bit_width(w)) : 53);
            if (need > 52 || b + need > best[j])
              break;
          }
          u = v;
        }
        if (need <= 52 && b + need <= best[j]) {
          if (b + need < best[j])
            ties[j].clear();
          best[j] = b + need;
          ties[j].push_back(b);
        }
      }
    }
    for (int j = i; j < q; ++j) {
      printf("%d %d %d", i, j, best[j]);
      for (int k : ties[j])
        printf(" %d", k);
      puts("");
    }
  }
}
