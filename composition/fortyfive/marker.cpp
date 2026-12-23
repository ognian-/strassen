// A subsequence matching the marked positions gives a necessary
// split bound. Also test subsequences bypassing the vulnerable marker.
#include <algorithm>
#include <bit>
#include <iostream>
using namespace std;
int n, c[6], w[32], bits[6], cut, mask[20], k;
long long visits;
int deficit(unsigned a, unsigned b, int len) {
  unsigned r = 0;
  for (int i = 0; i < len; i++, a >>= 1) {
    unsigned x = r | ((a & 1) ? b : ~b);
    r = x & ~(x - ((r << 1) | 1));
  }
  return len - popcount(r & ((1u << len) - 1));
}
bool binary;
int encode(int w, int s) {
  return (w & ((1 << s) - 1)) | (2 << s) | ((w >> s) << (s + 2));
}
bool win(int split) {
  for (int i = 0; i < 20; i++)
    for (int j = 0; j < i; j++) {
      int a = mask[i], b = mask[j];
      if (deficit(a, b, split) + deficit(a >> split, b >> split, n - split) <
              3 ||
          (binary ? deficit(encode(a, split), encode(b, split), n + 2) < 3
                  : deficit(a, b, n) < 2))
        return false;
    }
  return true;
}
bool visit(int d, int u, bool marker) {
  int a = 32, b = 32, missing = 0;
  for (int v : c) {
    if (v < a)
      b = a, a = v;
    else if (v < b)
      b = v;
    missing += max(0, 2 - v);
  }
  // At most one symbol has fewer than two copies.
  if (missing > n - d + 1)
    return false;
  if (d == n) {
    if (a + b < 3)
      return false;
    visits++;
    int j = 0;
    for (int t = 0; t < 64; t++)
      if (popcount(unsigned(t)) == 3) {
        int z = 0;
        for (int i = 0; i < 6; i++)
          if (t >> i & 1)
            z |= bits[i];
        mask[j++] = z;
      }
    for (int s = 0; s <= (marker ? n / 2 : 0); s++)
      if (win(s)) {
        cut = s;
        return true;
      }
    return false;
  }
  for (int i = 0; i < min(u + 1, 6); i++) {
    w[d] = i;
    bits[i] |= 1 << d;
    c[i]++;
    if (visit(d + 1, max(u, i + 1), marker))
      return true;
    c[i]--;
    bits[i] ^= 1 << d;
  }
  return false;
}
int main(int argc, char **argv) {
  bool marker = true;
  binary = argc > 1;
  for (n = 12; n <= 13; n++) {
    visits = 0;
    bool ok = visit(0, 0, marker);
    cout << n << " " << visits;
    if (ok) {
      cout << " " << cut;
      for (int i = 0; i < n; i++)
        cout << " " << w[i];
    }
    cout << endl;
    if (ok)
      return 0;
  }
  return 0;
}
