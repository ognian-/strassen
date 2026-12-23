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
    auto report = [&](Row h) {
      Row v = apply(h);
      int larger = 0, bad = 0, reduced = 0;
      for (int j = 0; j < m; j++)
        if (j % 3) {
          larger += h[j] > old[j];
          reduced += h[j] < old[j];
          bad += v[j] > h[j];
        }
      cout << larger << " " << reduced << " " << bad << " ";
      for (auto x : peaks)
        cout << x << " ";
      cout << endl;
    };
    report(old);
    report(best);
    for (int k : {1, 2, 4, 8, 16, 32, 64, 128}) {
      Row h = old;
      for (int j = 0; j < m; j++)
        if (j % 3 && old[j] != *max_element(old.begin(), old.end()) &&
            old[j] > best[j])
          h[j] -= (old[j] - best[j]) * k / 128;
      report(h);
    }
    for (int i = 1; i <= 512; i++) {
      Row v = apply(w);
      bool stop = true;
      for (int j = 0; j < m; ++j)
        if (j % 3) {
          if (v[j] > w[j])
            stop = false;
          w[j] = max(w[j], v[j]);
          assert(w[j] <= best[j]);
        }
      if (!(i & (i - 1)) || stop)
        report(w);
      if (stop)
        break;
    }
    for (auto x : w)
      cout << x << " ";
    cout << endl;
  }
}
