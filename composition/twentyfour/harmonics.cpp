// Rank tables in native mask order. Two separate ranks, then two joint ranks.
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <iostream>
using namespace std;
using U = uint64_t;
struct Row {
  U x, y, z;
  void sub(Row a) {
    U b = ~x & a.x;
    z ^= a.z ^ (~y & a.y) ^ (b & ~(y ^ a.y));
    y ^= a.y ^ b;
    x ^= a.x;
  }
};
struct Basis {
  U piv[64] = {};
  int rank = 0;
  void add(U x) {
    while (x) {
      auto &r = piv[__builtin_ctzll(x)];
      if (r)
        x ^= r;
      else {
        r = x;
        rank++;
        return;
      }
    }
  }
};
int main() {
  int panels;
  cin >> panels;
  while (panels--) {
    Row a[16];
    for (auto &r : a)
      cin >> r.x >> r.y >> r.z;
    for (unsigned mask = 0; mask < 65536; mask++) {
      Basis s2, s3;
      Row stack[16], piv[64];
      int n = 0, rk = 0;
      for (unsigned y = mask; y; y &= y - 1) {
        auto r = a[__builtin_ctz(y)];
        if (r.x) {
          s2.add(r.x);
          s3.add(r.x);
        } else if (r.y) {
          s2.add(r.y);
          s3.add(r.y);
        } else
          s3.add(r.z);
        stack[n++] = r;
      }
      putchar(s2.rank);
      putchar(s3.rank);
      U used = 0;
      for (int d = 1; d <= 3; d++) {
        int k = 0;
        for (int i = 0; i < n; i++) {
          auto r = stack[i];
          while (r.x) {
            int j = __builtin_ctzll(r.x);
            if (used >> j & 1)
              r.sub(piv[j]);
            else {
              used |= U(1) << j;
              piv[j] = r;
              rk++;
              break;
            }
          }
          if (!r.x && (r.y | r.z))
            stack[k++] = {r.y, r.z, 0};
        }
        n = k;
        if (d >= 2)
          putchar(rk);
      }
    }
  }
}
