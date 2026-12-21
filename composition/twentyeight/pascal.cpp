// Simultaneous 24 by 24 deletion minors, followed by multivariate differences.
#include <algorithm>
#include <array>
#include <cassert>
#include <gmpxx.h>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Z = mpz_class;
constexpr int N = 24;
using row = array<Z, N + 1>;
using arg = array<int, 4>;
int c[N + 1][N][15];
row a[N];
row minors(arg p) {
  long m[15] = {1, p[0], p[1], p[2], p[3]};
  int pos = 5;
  for (int i = 0; i < 4; i++)
    for (int j = i; j < 4; j++)
      m[pos++] = i == j ? long(p[i]) * (p[i] - 1) / 2 : long(p[i]) * p[j];
  for (int i = 0; i < N; i++)
    for (int j = 0; j <= N; j++) {
      long t = 0;
      for (int k = 0; k < 15; k++)
        t += m[k] * c[j][i][k];
      a[i][j] = t;
    }
  int order[N + 1];
  iota(order, order + N + 1, 0);
  int parity = 1;
  Z v;
  for (int k = 0; k < N; k++) {
    if (a[k][k] == 0) {
      int i = k, j = k;
      while (j <= N) {
        for (i = k; i < N; i++)
          if (a[i][j] != 0)
            break;
        if (i < N)
          break;
        j++;
      }
      if (j > N)
        return {};
      if (i != k) {
        swap(a[i], a[k]);
        parity = -parity;
      }
      if (j != k) {
        for (auto &r : a)
          swap(r[k], r[j]);
        swap(order[k], order[j]);
        parity = -parity;
      }
    }
    for (int i = k + 1; i < N; i++) {
      int b = a[i][k] != 0;
      for (int j = k + 1; j <= N; j++) {
        bool mul = b && a[k][j] != 0;
        if (!mul && a[i][j] == 0)
          continue;
        v = a[k][k] * a[i][j];
        if (mul)
          mpz_submul(v.get_mpz_t(), a[k][j].get_mpz_t(), a[i][k].get_mpz_t());
        if (k)
          mpz_divexact(a[i][j].get_mpz_t(), v.get_mpz_t(),
                       a[k - 1][k - 1].get_mpz_t());
        else
          swap(a[i][j], v);
      }
    }
  }
  row out;
  out[order[N]] = parity * a[N - 1][N - 1];
  for (int i = N - 1; i >= 0; i--) {
    v = 0;
    for (int j = i + 1; j <= N; j++)
      mpz_submul(v.get_mpz_t(), out[order[j]].get_mpz_t(), a[i][j].get_mpz_t());
    mpz_divexact(out[order[i]].get_mpz_t(), v.get_mpz_t(), a[i][i].get_mpz_t());
  }
  for (int i = 1; i <= N; i += 2)
    out[i] = -out[i];
  return out;
}

void emit(const row &v) {
  for (auto &t : v)
    cout << t << " ";
  cout << "\n";
}
struct tally {
  array<int, 3> counts{};
  Z sum;
  int bad = -1;
  void add(const Z &z, int k) {
    if (!sgn(z) && bad < 0)
      bad = k;
    counts[sgn(z) + 1]++;
    sum += z;
  }
  void put() {
    for (int x : counts)
      cout << x << " ";
    cout << sum << " " << bad << " ";
  }
};
using totals = array<tally, N + 1>;
// While gaps stay fixed every matrix entry is quadratic in the minimum.
// Check every single value below the certified cone, reducing modulo 65537
// and falling back to exact minors on any inconclusive modular test.
constexpr long prime = 65537;
long invs[prime];
using modrow = array<long, N + 1>;
bool modular(modrow *t) {
  long b[N + 1];
  for (int k = 0; k < N; k++) {
    int i = k;
    while (i < N && !(t[i][k] % prime))
      i++;
    if (i == N)
      return false;
    if (i != k)
      swap(t[i], t[k]);
    long r = invs[((t[k][k] % prime) + prime) % prime];
    for (int j = k + 1; j <= N; j++)
      t[k][j] = (t[k][j] % prime) * r % prime;
    for (i = k + 1; i < N; i++) {
      long q = t[i][k] % prime;
      if (q)
        for (int j = k + 1; j <= N; j++)
          t[i][j] -= q * t[k][j];
    }
  }
  b[N] = -1;
  for (int k = N - 1; k >= 0; k--) {
    long v = 0;
    for (int j = k + 1; j <= N; j++)
      v -= t[k][j] * b[j];
    b[k] = v % prime;
    if (!b[k])
      return false;
  }
  return true;
}
void range(int a, int d) {
  invs[1] = 1;
  for (int i = 2; i < prime; i++)
    invs[i] = prime - invs[prime % i] * (prime / i) % prime;
  long count[4]{}, fallback[4]{};
  vector<pair<arg, int>> zeros;
  for (int g = 1; g <= a; g++)
    for (int x = 0; x <= g; x++)
      for (int y = 0; y <= g - x; y++) {
        int z = g - x - y;
        int h = (x != 0) + (y != 0) + (z != 0);
        if (h > 1 && g > d)
          continue;
        modrow v[N], b[N], e[N], t[N];
        for (int i = 0; i < N; i++)
          for (int j = 0; j <= N; j++) {
            auto k = c[j][i];
            v[i][j] = k[0] + x * k[2] + y * k[3] + z * k[4] +
                      k[9] * x * (x - 1) / 2 + k[10] * x * y + k[11] * x * z +
                      k[12] * y * (y - 1) / 2 + k[13] * y * z +
                      k[14] * z * (z - 1) / 2;
            b[i][j] = k[1] + x * k[6] + y * k[7] + z * k[8];
            e[i][j] = k[5];
          }
        for (int m = 0; m < 19 + 32 * g; m++) {
          for (int i = 0; i < N; i++)
            for (int j = 0; j <= N; j++) {
              t[i][j] = v[i][j];
              v[i][j] += b[i][j];
              b[i][j] += e[i][j];
            }
          count[h]++;
          if (!modular(t)) {
            fallback[h]++;
            arg p = {m, x, y, z};
            row r = minors(p);
            for (int l = 0; l <= N; l++)
              if (r[l] == 0)
                zeros.push_back({p, l});
          }
        }
      }
  for (int i = 1; i <= 3; i++)
    cout << count[i] << " " << fallback[i] << " ";
  cout << "\n";
  for (auto [p, l] : zeros)
    cout << p[0] << " " << p[1] << " " << p[2] << " " << p[3] << " " << l
         << "\n";
}
int main() {
  int cap;
  cin >> cap;
  for (auto &u : c)
    for (auto &v : u)
      for (auto &w : v) {
        cin >> w;
        assert(abs(w) < 100000);
      }
  int tests;
  cin >> tests;
  vector<arg> check(tests);
  for (auto &p : check) {
    for (int &x : p)
      cin >> x;
  }
  int shift = 0, slope = 0;
  if (cin >> shift)
    cin >> slope;
  if (cap == -2) {
    range(shift, slope);
    return 0;
  }
  for (auto p : check) {
    p[0] += shift + slope * (p[1] + p[2] + p[3]);
    emit(minors(p));
  }
  if (cap < 0)
    return 0;
  assert(cap <= 48);
  int w = cap + 1;
  vector<int> idx(w * w * w * w, -1);
  auto code = [&](arg p) { return ((p[0] * w + p[1]) * w + p[2]) * w + p[3]; };
  vector<arg> points;
  for (int i = 0; i <= cap; i++)
    for (int j = 0; j <= cap - i; j++)
      for (int k = 0; k <= cap - i - j; k++)
        for (int l = 0; l <= cap - i - j - k; l++) {
          arg p = {i, j, k, l};
          idx[code(p)] = int(points.size());
          points.push_back(p);
        }
  vector<row> table(points.size());
  using item = array<totals, 2>;
  array<item, 5> bins;
  vector<pair<int, int>> zeros;
  for (int stage = 0; stage < 2; stage++) {
    for (int q = 0; q < int(points.size()); q++) {
      arg p = points[q];
      int b = 0;
      for (int t = 1; t <= 3; t++)
        if (p[t])
          b = b ? 4 : t;
      p[0] += shift + slope * (p[1] + p[2] + p[3]);
      if (!stage)
        table[q] = minors(p);
      for (int j = 0; j <= N; j++) {
        bins[b][stage][j].add(table[q][j], q);
        if (!stage && table[q][j] == 0)
          zeros.push_back({q, j});
      }
    }
    if (stage)
      break;
    for (int i = 0; i < 4; i++)
      for (auto p : points)
        if (!p[i]) {
          row *ptr[49];
          int n = cap - accumulate(p.begin(), p.end(), 0);
          for (int j = 0; j <= n; j++) {
            p[i] = j;
            ptr[j] = &table[idx[code(p)]];
          }
          for (int d = 1; d <= n; d++)
            for (int j = n; j >= d; j--)
              for (int k = 0; k <= N; k++)
                (*ptr[j])[k] -= (*ptr[j - 1])[k];
        }
  }
  cout << zeros.size() << "\n";
  for (auto [i, j] : zeros)
    cout << i << " " << j << "\n";
  for (auto &a : bins)
    for (auto &h : a) {
      for (auto &t : h)
        t.put();
      cout << "\n";
    }
  // Check Newton evaluations independently beyond the sampled simplex.
  for (auto p : check) {
    Z B[4][49];
    for (int i = 0; i < 4; i++)
      for (int j = 0; j <= cap; j++)
        mpz_bin_uiui(B[i][j].get_mpz_t(), p[i], j);
    row out;
    Z v;
    for (int q = 0; q < int(points.size()); q++) {
      v = 1;
      for (int i = 0; i < 4; i++)
        v *= B[i][points[q][i]];
      if (v == 0)
        continue;
      for (int j = 0; j <= N; j++)
        mpz_addmul(out[j].get_mpz_t(), table[q][j].get_mpz_t(), v.get_mpz_t());
    }
    emit(out);
  }
}
