// Cost of each possible coverage mask of a pair of forms.
// Compress the XOR signatures using the independent coordinate bits.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
int main() {
  int n, b;
  cin >> n >> b;
  vector<int> ok(n), cost(n);
  vector<int> active;
  for (int h = 0; h < n; h++) {
    int u;
    cin >> u;
    cin >> ok[u] >> cost[u];
    if (ok[u])
      active.push_back(u);
  }
  sort(active.begin(), active.end(),
       [&](int a, int b) { return pair{cost[a], a} < pair{cost[b], b}; });
  int all = (1 << b) - 1;
  vector<array<int, 3>> best(all + 1, {10000, -1, -1});
  long long visits = 0;
  for (int i = 0; i < int(active.size()); i++) {
    int x = active[i], m = ok[x];
    for (int j = 0; j < i; j++) {
      int y = active[j], both = m & ok[y];
      if (!both)
        continue;
      ++visits;
      int a = both & ok[x ^ y];
      int d = cost[x] + cost[y];
      if (a && d < best[a][0])
        best[a] = {d, x, y};
    }
  }
  assert(best[all][0] == 10000);
  cout << visits << " " << active.size() << "\n";
  for (int i = 1; i <= all; i++)
    if (best[i][0] < 10000)
      cout << i << " " << best[i][0] << " " << best[i][1] << " " << best[i][2]
           << "\n";
}
