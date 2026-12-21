#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Z = long long;
int main() {
  int n, d, fee;
  while (cin >> n >> d >> fee) {
    int lo = 3 * d / 4;
    vector<int> cost(n), hit(n);
    for (int i = 0; i < n; i++)
      cin >> cost[i] >> hit[i];
    int seq[15][512];
    vector<int> next;
    Z base = 0;
    for (auto &r : seq) {
      int k = 0, t = 0;
      for (int &x : r) {
        cin >> x;
        t += cost[x];
        if (t > d || !hit[x])
          continue;
        if (int(next.size()) <= k)
          next.push_back(t);
        else
          next[k] = min(next[k], t);
        k++;
      }
    }
    for (int t : next)
      base += d - max(lo, t);
    // Time of the ith hit in the oracle is the minimum over traversals.
    for (int i = 0; i < 15; i++)
      for (int j = 0; j < 15; j++) {
        vector<int> used(n);
        for (int k = 0; k <= 512; k++) {
          if (k)
            used[seq[i][k - 1]] = 1;
          int t = 0, h = 0, loss = -1000;
          Z area = base;
          auto read = [&](int x) {
            t += cost[x];
            if (t > d)
              return false;
            if (hit[x]) {
              if (t > lo)
                loss = max(loss, int(lower_bound(next.begin(), next.end(), t) -
                                     next.begin()) -
                                     h);
              h++;
              area -= d - max(t, lo);
            }
            return true;
          };
          for (int p = 0; p < k; p++)
            if (!read(seq[i][p]))
              break;
          int past = h;
          if (i != j && k < 512)
            t += fee;
          if (t <= d)
            for (int x : seq[j])
              if (!used[x] && !read(x))
                break;
          loss = max(loss, int(next.size()) - h);
          cout << past << " " << loss << " " << area << "\n";
        }
      }
  }
}
