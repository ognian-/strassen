// Choose a smallest available mask among the first ten. The exclusion of
// earlier bits removes duplicates.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Z = uint64_t;
array<vector<Z>, 12> W;
array<int, 12> X{};
array<Z, 12> visits{};
Z count0 = 0;
int top = 0;
void solve(int k, Z a, size_t n) {
  auto &v = W[k];
  ++visits[k];
  int h = 65;
  Z first = 0;
  for (unsigned i = 0; i < min(size_t(10), n); ++i) {
    auto z = v[i] & a;
    int p = popcount(z);
    if (p < h) {
      h = p;
      first = z;
      if (!p)
        return;
    }
  }
  while (first) {
    Z bit = first & -first;
    a ^= bit;
    first ^= bit;
    if (k == 2) {
      Z y = a;
      for (size_t h = 0; h < n; h++)
        if (!(bit & v[h]) && !(y &= v[h]))
          break;
      while (y) {
        ++count0;
        for (int l = top; l > 2; l--)
          cout << X[l] << " ";
        cout << countr_zero(bit) << " " << countr_zero(y) << endl;
        y &= y - 1;
      }
    } else {
      auto &u = W[k - 1];
      size_t i = 0;
      for (size_t j = 0; j < n; j++) {
        auto r = v[j];
        u[i] = r;
        i += !(r & bit);
      }
      assert(i);
      X[k] = countr_zero(bit);
      solve(k - 1, a, i);
    }
  }
}
int main() {
  int n, m, d;
  cin >> n >> m >> d;
  assert(n == 61 && (d == 9 || d == 10));
  for (auto &x : W)
    x.resize(m);
  for (Z &r : W[d]) {
    Z z;
    cin >> r >> z;
    assert(!z && r && !(r >> n));
  }
  top = d;
  solve(d, (Z(1) << n) - 1, m);
  cout << "count " << count0;
  for (int i = d; i > 1; i--)
    cout << " " << visits[i];
  cout << endl;
}
