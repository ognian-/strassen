#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
// Exact maximum of the loss of each uniform lottery over both degrees.
using cost = int64_t;
struct Peak {
  cost n = 0, d = 1;
  int arg = 0;
  void add(cost a, cost b, int j) {
    if (__int128(a) * d > __int128(n) * b) {
      n = a;
      d = b;
      arg = j;
    }
  }
};
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int k, t;
  cin >> k >> t;
  vector<unsigned> menu(k);
  for (auto &m : menu) {
    cin >> m;
    assert(m && m < 32768);
  }
  while (t--) {
    vector<Peak> result(k);
    for (int j = 0; j < 1024; j++) {
      cost x[15];
      for (auto &v : x) {
        cin >> v;
        assert(0 <= v && v < (1LL << 40));
      }
      auto [lo, hi] = minmax_element(x, x + 15);
      cost top = *hi, d = max<cost>(1, top - *lo);
      cost a[128] = {}, b[256] = {};
      for (unsigned m = 1; m < 128; m++)
        a[m] = a[m & (m - 1)] + top - x[countr_zero(m)];
      for (unsigned m = 1; m < 256; m++)
        b[m] = b[m & (m - 1)] + top - x[7 + countr_zero(m)];
      for (int q = 0; q < k; q++) {
        auto m = menu[q];
        result[q].add(a[m & 127] + b[m >> 7], d, j);
      }
    }
    for (int q = 0; q < k; q++) {
      auto z = result[q];
      cout << z.n << ' ' << z.d * popcount(menu[q]) << ' ' << z.arg << '\n';
    }
  }
  assert(cin);
}
