// Iterate purchased supports by weight. A new plane uses all purchased bits.
// Order the three forms by their highest set bits, so just one pair remains.
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using U = unsigned;
int main() {
  int n, b;
  cin >> n >> b;
  vector<int> v(n);
  vector<U> ok(n);
  for (int j = 0; j < n; j++) {
    int i, k;
    cin >> i;
    cin >> ok[i] >> k;
  }
  int c;
  cin >> c;
  vector<int> cols(c);
  for (auto &x : cols)
    cin >> x;
  U cap = 1 << c, all = (1 << b) - 1;
  vector<U> seen(cap), valid(cap);
  vector<int> addr(cap);
  for (U i = 1; i < cap; i++) {
    addr[i] = addr[i & (i - 1)] ^ cols[__builtin_ctz(i)];
    valid[i] = ok[addr[i]];
  }
  vector<U> win;
  long long visits = 0;
  for (int k = 2; win.empty(); k++) {
    for (U s = (1u << k) - 1; s < cap;) {
      visits++;
      U a = 0;
      for (U m = s; m; m &= m - 1)
        a |= seen[s ^ (m & -m)];
      // The missing sets of the three forms partition s. The least bit
      // is missing from the first, the least remaining from the second.
      for (U x = (s ^ (s & -s)); x && a != all; x = (x - 1) & s) {
        U h = valid[x] & ~a;
        if (!h)
          continue;
        U m = x ^ (x & -x);
        for (U y = m;; y = (y - 1) & m) {
          a |= h & valid[(s ^ x) | y] & valid[s ^ y];
          if (!y)
            break;
        }
      }
      seen[s] = a;
      if (a == all)
        win.push_back(s);
      U low = s & -s, z = s + low;
      s = z | (((s ^ z) >> 2) / low);
    }
  }
  cout << visits;
  for (auto x : win)
    cout << " " << x;
  cout << endl;
}
