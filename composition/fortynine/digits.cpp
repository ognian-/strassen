// A varying label placed according to two-bit parity.
#include <algorithm>
#include <bit>
#include <iostream>
using namespace std;
int n, word[20], seq[20], cut;
long long visits, tests;
unsigned e[20][2];
int deficit(unsigned a, unsigned b, int len) {
  unsigned r = 0;
  for (int i = 0; i < len; i++, a >>= 1) {
    unsigned x = r | ((a & 1) ? b : ~b);
    r = x & ~(x - ((r << 1) | 1));
  }
  return len - popcount(r & ((1u << len) - 1));
}
int words[20], query, marker, other;
bool visit(int d, int u) {
  if (u + n - d < 5)
    return false;
  if (d < n) {
    for (int i = 0; i < min(u + 1, 6); i++) {
      seq[d] = i;
      if (visit(d + 1, max(i + 1, u)))
        return true;
    }
    return false;
  }
  visits++;
  int l = 0;
  for (unsigned t = 0; t < 64; t++)
    if (popcount(t) == 3) {
      int w = 0;
      for (int k = 0; k < n; k++)
        w |= (t >> seq[k] & 1) << k;
      for (int j = 0; j < l; j++)
        if (deficit(word[j], w, n) < 2)
          return false;
      words[l] = t;
      word[l++] = w;
    }

  for (query = 0; query < 64; query++)
    if (popcount(unsigned(query)) == 2)
      for (marker = 0; marker < 4; marker++)
        for (cut = 0; cut <= n / 2; cut++)
          for (other = 0; other <= n; other++) {
            tests++;
            for (int i = 0; i < 20; i++) {
              int pos =
                  (popcount(unsigned(words[i] & query)) & 1) ? other : cut;
              e[i][0] = (word[i] & ((1 << pos) - 1)) | (((marker >> (popcount(unsigned(words[i] & query)) & 1)) & 1) << pos) |
                        ((word[i] >> pos) << (pos + 1));
              for (int j = 0; j < i; j++)
                if (deficit(e[j][0], e[i][0], n + 1) < 3)
                  goto next;
            }
            return true;
          next:;
          }
  return false;
}
int main() {
  for (n = 6; n <= 11; n++) {
    visits = tests = 0;
    bool ok = visit(0, 0);
    cout << n << " " << visits << " " << tests;
    if (ok) {
      cout << " " << cut << " " << other << " " << query << " " << marker;
      for (int i = 0; i < n; i++)
        cout << " " << seq[i];
    }
    cout << endl;
    if (ok)
      break;
  }
}
