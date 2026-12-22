#include <algorithm>
#include <array>
#include <cassert>
#include <gmpxx.h>
#include <iostream>
#include <vector>
using namespace std;
using Z = mpz_class;
using Row = array<Z, 3>;
int main() {
  int m, n;
  while (cin >> m >> n) {
    vector<Row> bank(m), cuts(n);
    for (auto &A : {&bank, &cuts})
      for (auto &r : *A)
        for (auto &v : r)
          cin >> v;
    vector<Z> eval(m);
    Z high = 1, low = 2, U, V, D;
    int hits = 0;
    for (int i = 0; i < n; ++i)
      for (int j = 0; j < i; ++j) {
        auto &[a, b, c] = cuts[i];
        auto &[x, y, z] = cuts[j];
        Z d = b * z - c * y;
        if (!d)
          continue;
        Z u = c * x - a * z, v = a * y - b * x;
        if (d < 0) {
          d = -d;
          u = -u;
          v = -v;
        }
        if (u < 0 || v < 0 || u > d || v > d)
          continue;
        ++hits;
        for (int k = 0; k < m; ++k) {
          auto &[p, q, r] = bank[k];
          eval[k] = abs(p * d + q * u + r * v);
        }
        nth_element(eval.begin(), eval.end() - 5, eval.end());
        auto &l = eval[m - 5];
        auto &h = *max_element(eval.end() - 5, eval.end());
        assert(h > 0);
        if (l * high < low * h ||
            (l * high == low * h &&
             (u * D < d * U || (u * D == d * U && v * D < d * V)))) {
          low = l;
          high = h;
          U = u;
          V = v;
          D = d;
        }
      }
    cout << hits << " " << low << " " << high << " " << U << " " << V << " "
         << D << endl;
  }
}
