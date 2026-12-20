// Exact order oracle. Bits in a frontier state describe all minimizing next
// tests.
#include <array>
#include <cassert>
#include <iostream>
using namespace std;
using Z = __int128;
using I = long long;
constexpr int N = 14, S = 1 << N;
int edge[S][N][16], choice[S];
Z cost[S];
I countOrders[S];
bool reached[S];
Z get() {
  string s;
  cin >> s;
  Z x = 0;
  for (char c : s) {
    x = x * 10 + (c - '0');
    assert(x < (Z(1) << 85));
  }
  return x;
}
int main() {
  ios::sync_with_stdio(false);
  for (int s = 0; s < S; s++)
    for (int j = 0; j < N; j++)
      if (!(s >> j & 1))
        for (auto &a : edge[s][j]) {
          cin >> a;
          assert(0 <= a && a < (1 << 26));
        }
  countOrders[S - 1] = 1;
  int c[16];
  while (cin >> c[0]) {
    for (int k = 1; k < 16; k++)
      cin >> c[k];
    Z w[3];
    for (auto &a : w)
      a = get();
    Z t[16];
    for (int k = 0; k < 16; k++)
      t[k] = c[k] * w[min(2, __builtin_popcount(k))];
    for (int s = S - 2; s >= 0; s--) {
      cost[s] = Z(1) << 126;
      choice[s] = 0;
      reached[s] = false;
      for (int j = 0; j < N; j++)
        if (!(s >> j & 1)) {
          int m = s | 1 << j;
          Z z = cost[m];
          for (int k = 0; k < 16; k++)
            z += t[k] * edge[s][j][k];
          if (z < cost[s]) {
            cost[s] = z;
            countOrders[s] = 0;
            choice[s] = 0;
          }
          if (z == cost[s]) {
            choice[s] |= 1 << j;
            countOrders[s] += countOrders[m];
          }
        }
    }
    I hi = cost[0] >> 60, lo = cost[0] & ((Z(1) << 60) - 1);
    cout << hi << " " << lo << " " << countOrders[0];
    reached[0] = true;
    for (int s = 0; s < S - 1; s++)
      if (reached[s]) {
        cout << " " << s << " " << choice[s];
        for (int j = 0; j < N; j++)
          if (choice[s] >> j & 1)
            reached[s | 1 << j] = true;
      }
    cout << endl;
  }
}
