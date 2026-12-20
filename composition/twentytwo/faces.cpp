// Exhaustion over the 16 complete-chart pilot up to permutations of four
// blocks.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using value = int64_t;
using signature = vector<value>;

int main() {
  // Separate and joint alternating intersection sums, including the empty term.
  value f[16], g[16];
  for (auto &x : f)
    cin >> x;
  for (auto &x : g)
    cin >> x;
  for (int n = 0; n <= 16; ++n) {
    int total = 0, failed = 0, orbits = 0;
    int witness[4] = {};
    for (int sel = 0; sel < 65536; ++sel) {
      if (__builtin_popcount(sel) != n)
        continue;
      array<int, 4> k{};
      for (int i = 0; i < 4; i++)
        k[i] = (sel >> (4 * i)) & 15;
      if (!is_sorted(k.begin(), k.end()))
        continue;
      ++orbits;
      int ways = 0;
      do
        ++ways;
      while (next_permutation(k.begin(), k.end()));
      total += ways;
      int N = 1 << n;
      vector<value> E(N), Z(N);
      vector<int> label(N), live(N);
      // mask j indexes selected bits in increasing physical order
      for (int j = 0, m = 0; j < N; ++j, m = (m - sel) & sel) {
        label[j] = m;
        value x = 1, y = 1;
        for (int h = 0; h < 4; h++) {
          int t = (m >> (4 * h)) & 15;
          x *= f[t];
          y *= g[t];
        }
        E[j] = Z[j] = x - y;
      }
      for (int i = 1; i < N; i *= 2)
        for (int j = 0; j < N; j++)
          if (!(j & i))
            Z[j] += Z[j | i];
      map<signature, int> seen;
      for (int m = N - 1; m >= 0; --m) {
        value scale = 1LL << __builtin_popcount(m);
        signature s{E[m], scale * Z[m]};
        for (int i = 1; i < N; i *= 2) {
          if (!(m & i)) {
            live[m] |= live[m | i];
            if (E[m] != E[m | i])
              live[m] |= i;
          }
          s.push_back((m & i) ? 0 : scale * (Z[m] - 2 * Z[m | i]));
          for (int j = 1; j < i; j *= 2)
            s.push_back((m & (i | j))
                            ? 0
                            : scale * (Z[m] - 2 * (Z[m | i] + Z[m | j]) +
                                       4 * Z[m | i | j]));
        }
        auto [it, newkey] = seen.emplace(move(s), m);
        if (newkey || live[it->second] == live[m])
          continue;
        if (!failed) {
          int other = it->second;
          int z = 0;
          while (z < N && E[z | other] == E[z | m])
            ++z;
          assert(z < N);
          witness[0] = sel;
          witness[1] = label[m];
          witness[2] = label[other];
          witness[3] = label[z];
        }
        failed += ways;
        break;
      }
    }
    cout << n << ' ' << orbits << ' ' << total << ' ' << failed;
    for (auto x : witness)
      cout << ' ' << x;
    cout << '\n';
    if (failed)
      break;
  }
}
