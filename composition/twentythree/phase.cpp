// Dynamic programming on the actual 14-test order lattice.
// Each edge has 16 charges, aggregated by record class modulo sixteen.
#include <array>
#include <cassert>
#include <iostream>
#include <limits>
using namespace std;
constexpr int N = 14, S = 1 << N;
using I = long long;
array<array<array<I, 16>, N>, S> table;
int main() {
  for (int s = 0; s < S; s++)
    for (int j = 0; j < N; j++)
      if (!(s >> j & 1)) {
        auto &a = table[s][j];
        for (auto &t : a)
          cin >> t;
        for (int step = 1; step < 16; step *= 2)
          for (int k = 0; k < 16; k++)
            if (!(k & step)) {
              I u = a[k], v = a[k + step];
              a[k] = u + v;
              a[k + step] = u - v;
            }
      }
  int x, y, p, q;
  I val[S] = {}, count[S] = {};
  int pos[S] = {};
  count[S - 1] = 1;
  while (cin >> x >> y >> p >> q) {
    for (int s = S - 2; s >= 0; s--) {
      val[s] = numeric_limits<I>::max();
      for (int j = 0; j < N; j++)
        if (!(s >> j & 1)) {
          int t = s | (1 << j);
          auto &a = table[s][j];
          I z = 4 * a[0] + 2 * (p * a[x] + q * a[y]) + p * q * a[x ^ y];
          assert(z >= 0);
          I w = z + val[t];
          if (w < val[s]) {
            val[s] = w;
            count[s] = count[t];
            pos[s] = j;
          } else if (w == val[s])
            count[s] += count[t];
        }
    }
    cout << val[0] << " " << count[0];
    for (int s = 0; s < S - 1; s |= 1 << pos[s])
      cout << " " << pos[s];
    cout << "\n";
  }
}
