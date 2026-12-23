// Unit residues, integer upper rounding, one trit per inverse letter.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Z = long long;
using Big = __int128;
using Row = vector<Z>;
constexpr Z scale = 1000000000000000LL;
Z up(Big n, Z q = scale) { return (n + q - 1) / q; }
int main() {
  int m, n;
  while (cin >> m >> n) {
    Row c(151);
    for (auto &x : c)
      cin >> x;
    vector<vector<pair<int, int>>> T;
    int size = m;
    for (int i = 0; i < n; ++i)
      size *= 3;
    // For stage r, reduction of a successor modulo r commutes
    // with reducing its incoming lift modulo 3r.
    T.resize(size);
    for (int y = 1; y < size; ++y)
      if (y % 3) {
        int x = y;
        for (int t = 1; t <= 150; t++) {
          x = (x * 2) % size;
          if (x % 9 == 4 || x % 9 == 7)
            T[y].push_back({t, x / 3});
        }
      }
    Row peaks;
    auto apply = [&](Row h) {
      peaks.clear();
      for (int i = 0; i < n; ++i) {
        Z peak = *max_element(h.begin(), h.end());
        assert(peak < 1000 * scale); // kept far below accumulator range
        peaks.push_back(peak);
        int r = h.size();
        Row v(3 * r);
        for (int y = 1; y < 3 * r; ++y)
          if (y % 3) {
            Big t = Big(c[0]) * peak;
            for (auto [j, k] : T[y])
              t += Big(c[j]) * h[k % r];
            v[y] = up(t);
          }
        swap(v, h);
      }
      Row a(m);
      for (int y = 0; y < size; ++y)
        a[y % m] = max(a[y % m], h[y]);
      return a;
    };
    Row w(m);
    for (int j = 0; j < m; j++)
      if (j % 3)
        w[j] = scale;

    Row old(m), best(m);
    for (auto &x : old)
      cin >> x;
    for (auto &x : best)
      cin >> x;
    int iteration = 0;
    for (; iteration < 1500; ++iteration) {
      Row v = apply(w);
      bool done = true;
      for (int i = 0; i < m; i++)
        if (i % 3) {
          done &= v[i] <= w[i];
          w[i] = max(v[i], w[i]);
          assert(w[i] <= best[i]);
        }
      if (done)
        break;
    }
    cout << iteration << " ";
#ifdef ACTIVE
    for (auto x : apply(w))
      cout << x << " ";
#endif
    for (auto x : w)
      cout << x << " ";
    cout << endl;
  }
}
