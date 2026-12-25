// How many controller states when exactly a specified set can be cleared?
#include "../twentyfive/charts.hpp"
#include <bit>
using namespace digits;
using Eq = __uint128_t;

void count(const Grid &f) {
  vector<int> live(N);
  vector<Eq> same(N);
  vector<Z> ans(N);
  vector<int> types(N);
  for (int m = N - 1; m >= 0; --m) {
    int k = 0;
    Eq r = 0;
    bool alias = true;
    for (int i = 0; i < P; ++i) {
      alias &= f[m][2 * i] == f[m][2 * i + 1];
      for (int j = 0; j < i; ++j) {
        if (f[m][2 * i] == f[m][2 * j] && f[m][2 * i + 1] == f[m][2 * j + 1])
          r |= Eq(1) << k;
        ++k;
      }
    }
    if (alias)
      r |= Eq(1) << k;
    for (int b = 1; b < N; b *= 2)
      if (!(m & b)) {
        int x = m | b;
        live[m] |= live[x];
        if (f[x] != f[m])
          live[m] |= b;
        r &= same[x];
      }
    same[m] = r;
    k = 0;
    int classes = 0;
    for (int i = 0; i < P; ++i) {
      bool first = true;
      for (int j = 0; j < i; ++j) {
        if (r >> k & 1)
          first = false;
        ++k;
      }
      classes += first;
    }
    types[m] = classes * (2 - int(r >> k & 1));
    assert(!(m & live[m]));
    int dead = (N - 1) ^ (m | live[m]);
    // Enumerate the masks of permitted clears for which m is a top
    // representative. Permitted live bits double the price independently.
    for (int q = live[m];; q = (q - 1) & live[m]) {
      ans[dead | q] += Z(types[m]) << popcount(unsigned(q));
      if (!q)
        break;
    }
  }
  for (const auto &v : {live, types}) {
    for (auto x : v)
      cout << x << ' ';
    cout << '\n';
  }
  for (auto x : ans)
    cout << x << ' ';
  cout << '\n';
}

Grid card(const Charts &c, int k) {
  auto axes = c.menus[k];
  Grid g(N);
  for (int z = 0; z < 2; z++) {
    if (z)
      axes[13] = axes[12];
    vector<int> index(N);
    for (int m = 1; m < N; m++)
      index[m] = index[m & (m - 1)] | (1 << axes[__builtin_ctz(m)]);
    for (int i = 0; i < P; i++)
      for (int m = 0; m < N; m++) {
        auto &fr = c.records[i];
        auto r = fr.rank[index[m]];
        for (int d = 0; d < 2; d++)
          g[m][2 * i + z][d] = (m ? (__builtin_parity(m) ? 1 : -1) : 0) *
                               (Z(1) << (fr.width - r[d]));
      }
  }
  for (int b = 1; b < N; b *= 2)
    for (int m = 0; m < N; m++)
      if (m & b)
        for (int i = 0; i < 2 * P; i++)
          for (int d = 0; d < 2; d++)
            g[m][i][d] += g[m ^ b][i][d];
  return g;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  Charts c;
  for (int k = 0; k < int(c.menus.size()); ++k) {
    Grid e = c.read(k);
    count(e);
    count(card(c, k));
    Grid tie(N), left(N);
    for (int m = 0; m < N; m++)
      for (int s = 0; s < 2 * P; s++)
        for (int d = 0; d < 2; d++) {
          auto x = abs(e[m | A][s][d]), y = abs(e[m | B][s][d]);
          tie[m][s][d] = (x <= y) + 2 * (y <= x);
          left[m][s][d] = x <= y ? 1 : 2;
          if (s % 2)
            assert(x == y);
        }
    count(tie);
    count(left);
  }
}
