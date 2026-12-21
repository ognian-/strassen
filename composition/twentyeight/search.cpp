// A section by two legs leaves a graph of forbidden vertices and pairs.
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
struct Entry {
  int size = -1, count = 0, all = 0, any = 0;
  void add(int b, int c, int x, int y) {
    if (b > size)
      *this = {b, c, x, y};
    else if (b == size) {
      count += c;
      all &= x;
      any |= y;
    }
  }
};
int main() {
  int n;
  while (cin >> n) {
    vector<int> a(n);
    for (int &x : a)
      cin >> x;
    for (int k : {3, 4}) {
      // bit 0 means the first two legs already contain an obstruction
      // bits 1..8 forbid a singleton. The remaining 28 forbid pairs.
      using U = unsigned long long;
      vector<int> ids(256);
      int p = 0;
      for (int i = 1; i < 256; i++)
        if (__builtin_popcount(i) <= 2)
          ids[i] = ++p;
      vector<U> mask(65536);
      for (int x : a)
        if (__builtin_popcount(x) <= k) {
          assert(__builtin_popcount(x >> 16) <= 2);
          mask[x & 65535] |= 1ull << ids[x >> 16];
        }
      for (int d = 1; d < 65536; d *= 2)
        for (int j = 0; j < 65536; j += 2 * d)
          for (int i = j; i < j + d; i++)
            mask[i + d] |= mask[i];
      Entry best;
      int rows = 0, trials = 0;
      U meet[256] = {};
      for (int t = 1; t < 256; t++)
        for (int x = t; x; x = (x - 1) & t)
          if (ids[x])
            meet[t] |= 1ull << ids[x];
      for (int i = 65535; i >= 0; i--) {
        if (mask[i] & 1)
          continue;
        ++rows;
        int b = __builtin_popcount(i);
        if (b + 8 < best.size)
          continue;
        ++trials;
        for (int t = 255; t >= 0; t--)
          if (!(meet[t] & mask[i])) {
            int x = i + (t << 16);
            best.add(b + __builtin_popcount(t), 1, x, x);
          }
      }
      cout << best.size << " " << best.count << " " << best.all << " "
           << best.any << " " << rows << " " << trials << " ";
    }
    cout << endl;
  }
}
