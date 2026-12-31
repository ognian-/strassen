// Cover all pairs still tied under the two installed relations, including the
// origin.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;

using Half = uint64_t;
using Wide = __uint128_t;
template <class U> int first(U x) {
  return Half(x) ? countr_zero(Half(x)) : 64 + countr_zero(Half(Wide(x) >> 64));
}
template <class U> struct Cover {
  array<vector<U>, 10> W;
  array<int, 10> X{};
  array<Half, 10> visits{};
  Half count = 0;
  int top = 0;
  void solve(U avail, int k) {
    auto &v = W[k];
    visits[k]++;
    assert(!v.empty() && k >= 2);
    U x = avail & v.front();
    while (x) {
      U next = x & (-x);
      avail ^= next;
      x ^= next;
      if (k == 2) {
        U y = avail;
        for (U w : v)
          if (!(w & next) && !(y &= w))
            break;
        while (y) {
          count++;
          for (int l = top; l > 2; l--)
            cout << X[l] << ' ';
          cout << first(next) << ' ' << first(y) << '\n';
          y &= y - 1;
        }
      } else {
        auto &u = W[k - 1];
        u.clear();
        bool lost = false;
        for (U w : v)
          if (!(w & next)) {
            if (!(w & avail)) {
              lost = true;
              break;
            }
            u.push_back(w);
          }
        if (!lost) {
          X[k] = first(next);
          solve(avail, k - 1);
        }
      }
    }
  }
  void run(int n, int m, int d) {
    assert(n < int(8 * sizeof(U)) && d >= 2 && d <= 9);
    for (auto &x : W)
      x.reserve(m);
    for (int i = 0; i < m; i++) {
      Half low, high;
      cin >> low >> high;
      U w = (Wide(high) << 64) | low;
      assert(w && (w >> n) == 0);
      W[d].push_back(w);
    }
    top = d;
    solve((U(1) << n) - 1, d);
    cout << "count " << count;
    for (int i = d; i > 1; i--)
      cout << " " << visits[i];
    cout << endl;
  }
};
int main() {
  int n, m, d;
  while (cin >> n >> m >> d) {
    if (n < 64)
      Cover<Half>().run(n, m, d);
    else
      Cover<Wide>().run(n, m, d);
  }
}
