// Relative regret at all counts. All parity-independent prefixes are included.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Z = long long;
using Row = array<Z, 12>;
Row rows[2][1024][11];
int weights[10], nxt[1024][11], arity[1024], edit;
Z opt[1024][3];
Z excess(int k) {
  for (int m = 767; m >= 0; --m) {
    for (int j = 0; j < arity[m]; j++) {
      int i = nxt[m][j];
      auto &r = rows[k][m][i];
      Z price = 0;
      for (int h = 0; h < 10; h++)
        price += r[h + 2] * weights[h];
      Z a = price + r[0], b = price + r[1];
      if (!j) {
        opt[m][0] = a;
        opt[m][1] = b;
        opt[m][2] = a + b;
      } else {
        auto &d = opt[m | (1 << i)];
        opt[m][0] = min(opt[m][0], a + d[0]);
        opt[m][1] = min(opt[m][1], b + d[1]);
        opt[m][2] = min(opt[m][2], a + b + d[2]);
      }
    }
  }
  return opt[0][2] - opt[0][0] - opt[0][1];
}
void read() {
  for (auto &r : rows)
    for (auto &c : r)
      for (auto &t : c)
        for (auto &x : t)
          cin >> x;
  assert(cin);
  for (int m = 0; m < 768; m++) {
    int &l = arity[m];
    nxt[m][l++] = 10;
    for (int i = 0; i < 10; i++)
      if (!(m >> i & 1) && !(i >= 8 && (m & 800)))
        nxt[m][l++] = i;
  }
}
