// Stream a complete nine-row Walsh menu, preserving every tied signed result.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;
using Line = array<int, 16>;
struct Block {
  int cap = 0;
  int a[8] = {};
  bool ready = false;
};
using Stats = array<long long, 18>;
int lo[36], sz[36], alt[36];
int main() {
  int h = 0;
  for (int u = 0; u < 3; u++)
    for (int k = 0; k < 8; k++)
      for (int b = 1; b <= 1 + int(k % 2 == 0); b++) {
        lo[h] = 8 * (u == 2) + k;
        sz[h] = b * (1 + (u == 1));
        alt[h++] = b;
      }
  assert(h == 36);
  int n;
  int offset, warm;
  while (cin >> n >> offset >> warm) {
    Line live[9] = {};
    Block kept[2][9][36] = {};
    Stats stats = {};
    // At a warm arrival the last row of the previous tree is a full
    // sign vector. Evict its singletons and its pairs with clade one.
    if (warm)
      for (int d = 0; d < 36; d++)
        stats[6] += 3 * sz[d];
    int high = 0, amount = 0;
    for (int t = 0; t < n; t++) {
      int p = (t + offset) % 9;
      if (t >= 9)
        for (int d = 0; d < 36; d++)
          for (int pair = 0; pair < 2; ++pair) {
            auto &old = kept[pair][p][d];
            if (old.ready) {
              amount -= sz[d] << pair;
              stats[6] += sz[d] << pair;
            }
            old = {};
          }
      for (int &x : live[p])
        cin >> x;
      if (t < 8)
        continue;
      int peak = -1, ties = 0, best = 0;
      stats[0]++;
      // The logical first row and old neighbour pair leave. The physical
      // wrap uses the opposite order, hence a sign on all odd first modes.
      for (int z = 0; z < 9; z++)
        for (int pair = 0; pair <= int(z < 8); pair++) {
          int i = (t - 8 + z + offset) % 9, j = (i + 1) % 9;
          bool rev = pair && j == 0;
          for (int d = 0; d < 36; d++) {
            auto &b = kept[pair][i][d];
            int len = sz[d] << pair;
            int bits = __builtin_ctz(len);
            int a[8] = {};
            bool add = t == 8 || z + pair == 8;
            if (add) {
              assert(!b.ready);
              b = {};
              for (int l = 0; l < len; l++) {
                int offset = l % sz[d];
                int letter = lo[d] + offset % alt[d] + 8 * (offset / alt[d]);
                b.a[l] = live[(l < sz[d]) ^ rev ? i : j][letter];
                b.cap += abs(b.a[l]);
              }
              if (!b.cap)
                continue;
              b.ready = true;
              amount += len;
              if (!(warm && t == 8 && z + pair < 8)) {
                stats[6] += len;
                stats[5] += len;
                stats[4] += len * bits;
                stats[12]++;
              }
              for (int s = 1; s < len; s *= 2)
                for (int l = 0; l < len; l++)
                  if (!(l & s)) {
                    int x = b.a[l], y = b.a[l + s];
                    b.a[l] = x + y;
                    b.a[l + s] = x - y;
                  }
            }
            if (!b.ready)
              continue;
            stats[1]++;
            stats[2] += len;
            stats[3] += bits * len;
            stats[7] += rev;
            stats[8] += rev * (len / 2);
            // Independent direct sums on arrival. Unedited rows and their exact
            // coefficient vectors transport by the same permutation on later
            // hits.
            if (add) {
              for (int l = 0; l < len; l++) {
                int offset = l % sz[d];
                int letter = lo[d] + offset % alt[d] + 8 * (offset / alt[d]);
                a[l] = live[l < sz[d] ? i : j][letter];
              }
            }
            if (b.cap >= peak)
              stats[13]++;
            for (int q = 0; q < len; q++) {
              int x = (rev && q >= len / 2) ? -b.a[q] : b.a[q];
              if (add) {
                int y = 0;
                for (int l = 0; l < len; l++)
                  y += __builtin_parity(q & l) ? -a[l] : a[l];
                assert(x == y);
              }
              assert(abs(x) <= b.cap);
              if (abs(x) > peak) {
                peak = abs(x);
                ties = 0;
                best = x;
              }
              if (abs(x) == peak)
                ties++;
            }
          }
        }
      assert(ties > 0 && peak > 0);
      stats[16] = max(stats[16], (long long)amount);
      stats[17] = amount;
      stats[9] += ties;
      stats[10] += ties > 1;
      stats[11] += best;
      stats[14] += peak;
      high = max(high, ties);
    }
    stats[15] = high;
    for (auto z : stats)
      cout << z << " ";
    cout << "\n";
  }
}
