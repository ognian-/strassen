// Subset transform over raw positions, then remove dominated address classes.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
template <int N> void solve(int n, int m, int count, int full, int stop) {
  using F = array<uint64_t, N>;
  vector<int> rows(m);
  vector<F> kills(m);
  for (int i = 0; i < m; i++) {
    cin >> rows[i];
    for (int j = 0; j <= i; j++)
      if ((rows[i] & rows[j]) == rows[j])
        kills[i][j / 64] |= 1ull << (j % 64);
  }
  vector<F> a(1 << n);
  for (int i = 0; i < count; i++) {
    int s, j;
    cin >> s >> j;
    a[s][j / 64] |= 1ull << (j % 64);
  }
  for (int b = 1; b < (1 << n); b *= 2)
    for (int i = 0; i < (1 << n); i += 2 * b)
      for (int s = i; s < i + b; s++)
        for (int k = 0; k < N; k++)
          a[s + b][k] |= a[s][k];
  map<F, int> best;
  for (int s = 0; s < (1 << n); s++) {
    if (__builtin_popcount(s) >= stop)
      continue;
    F live = a[s], chosen{};
    int h = 0;
    for (int k = N - 1; k >= 0; k--)
      while (live[k]) {
        int i = k * 64 + 63 - __builtin_clzll(live[k]);
        h |= rows[i];
        chosen[k] |= 1ull << (i % 64);
        for (int j = 0; j <= k; j++)
          live[j] &= ~kills[i][j];
      }
    if (h == full) {
      auto [it, new_] = best.emplace(chosen, s);
      if (!new_ && __builtin_popcount(s) < __builtin_popcount(it->second))
        it->second = s;
    }
  }
  for (auto [f, s] : best) {
    cout << s;
    for (int i = 0; i < m; i++)
      if (f[i / 64] >> (i % 64) & 1)
        cout << " " << rows[i];
    cout << "\n";
  }
}
int main() {
  int n, m, c, t, stop;
  cin >> n >> m >> c >> t >> stop;
  assert(n <= 27 && m <= 1280);
  if (m <= 64)
    solve<1>(n, m, c, t, stop);
  else if (m <= 192)
    solve<3>(n, m, c, t, stop);
  else if (m <= 320)
    solve<5>(n, m, c, t, stop);
  else if (m <= 512)
    solve<8>(n, m, c, t, stop);
  else if (m <= 768)
    solve<12>(n, m, c, t, stop);
  else
    solve<20>(n, m, c, t, stop);
}
