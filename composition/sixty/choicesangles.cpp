// Specialize the LVIII corner recurrence at a general correlated loss.
// The driver includes the inherited transform just before main().
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;

using Quad = array<int, 4>;
Quad picks(int q) { return {0, 1, 2, q}; }
bool closure;
unsigned edge_cost(int s, int q, const vector<int> &L) {
  unsigned taken = 0, allow = 0;
  auto a = picks(q);
  for (int i = 0; i < 4; ++i) {
    int b = L[a[i]];
    if (closure ? (s & b) == s : s == b)
      taken |= 1u << i;
  }
  for (unsigned j = 0; j < 16; ++j)
    if (!(j & taken))
      allow |= 1u << j;
  return allow + 65536;
}

// include transform

int main() {
  int p, q, j;
  while (cin >> p >> q >> j) {
    array<vector<int>, 2> data = {vector<int>(30), vector<int>(30)};
    for (auto &L : data)
      for (auto &z : L)
        cin >> z;
    array<array<D, 2>, 2> sol;
    for (int b = 0; b < 2; ++b)
      for (int i = 0; i < 2; ++i) {
        closure = b;
        sol[b][i] = solve(data[i], p, q, j);
      }
    for (int x = 0; x < N; x++)
      if (popcount(unsigned(x ^ p)) == 8 && popcount(unsigned(x ^ q)) == 8) {
        auto a = sol[0][0][x], b = sol[0][1][x], c = sol[1][0][x],
             d = sol[1][1][x];
        assert((a >> 16) == (c >> 16) && (b >> 16) == (d >> 16));
        assert((a & c) == c && (b & d) == d && (c & d & 1));
        if ((a >> 16) == (b >> 16)) {
          assert((a & 8) == (b & 8));
          cout << x << " " << a << " " << b << " " << c << " " << d << "\n";
        }
      }
    cout << "-\n";
  }
}
