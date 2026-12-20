// Directed search for the star ideal. Keep all backgrounds, including ties on
// price, in the denominator. The Python pass certifies all ideals
// independently.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Z = __int128_t;
using Poly = array<Z, 38>;
vector<pair<int, int>> types;
vector<int> path;
long long backgrounds = 0, passing = 0, hits = 0, leaves = 0;
Poly extend(const Poly &p, int r, int d) {
  Poly q = p;
  for (int j = 1; j < 38; j++)
    q[j] += (r - 1) * p[j - 1] + (j > 1 ? d * p[j - 2] : 0);
  return q;
}
const int M = 54;
long long ways[M][13] = {};
Poly lower[M][13], upper[M][13];
void prepare(int m, int n) {
  for (int i = 0; i < m; i++) {
    if (i > 0) {
      auto [c, r] = types[i];
      auto [b, a] = types[i - 1];
      assert(c >= b && (c - r) * b >= (b - a) * c);
    }
    Poly p = {1};
    Z total = 1;
    auto [c, r] = types[i];
    for (int remaining = 0; remaining <= n - 6; remaining++) {
      auto pair = extend(
          extend(extend(extend(extend(p, 17, 1), 17, 1), 17, 1), 17, 1), 17, 1);
      auto triple = extend(pair, 17, 1);
      Z q = total * 1889568, s = q * 18;
      for (int j = n; j >= 0; j--) {
        s -= 2 * triple[n - j];
        q -= 2 * (j == n ? 0 : pair[n - j - 1]);
        lower[i][remaining][j] = s;
        upper[i][remaining][j] = s + 54 * q;
      }
      p = extend(p, r, c - r);
      total *= c;
      ways[i][remaining] = (remaining ? ways[i][remaining - 1] *
                                            (m - i + remaining - 1) / remaining
                                      : 1);
    }
  }
}

vector<array<int, 6>> menus;
vector<unsigned> cuts;
long long trials = 0;
bool limit = true;
void scan(int n, int start, const Poly &p, Z total) {
  if (int(path.size()) + 6 < n) {
    if (limit) {
      int remaining = n - 6 - path.size();
      int last = types.size() - 1;
      Z a = 0, b = 0;
      for (int i = 0; i <= min(n, int(2 * path.size())); i++) {
        a += p[i] * lower[start][remaining][i];
        b += p[i] * upper[last][remaining][i];
      }
      // Degrees above n have zero capacity but contribute demand.
      for (int i = n + 1; i <= int(2 * path.size()); i++) {
        a += p[i] * (lower[start][remaining][n] + 2);
        b += p[i] * (upper[last][remaining][n] + 2);
      }
      if (a > 0 || b <= 0) {
        backgrounds += ways[start][remaining];
        return;
      }
    }
    for (int j = start; j < int(types.size()); j++) {
      auto [c, r] = types[j];
      path.push_back(j);
      scan(n, j, extend(p, r, c - r), total * c);
      path.pop_back();
    }
    return;
  }
  backgrounds++;
  leaves++;
  // One P for each number of cyclic factors, shifted by the remaining
  // coloop positions. b=n is the central allowance throughout.
  Z e[7], mass = total;
  Poly q = p;
  for (int j = 6; j >= 0; j--) {
    Z cap = 0;
    for (int i = 0; i <= n - j; i++)
      cap += q[i];
    e[j] = mass - 2 * cap;
    if (j) {
      q = extend(q, 17, 1);
      mass *= 18;
    }
  }
  if (e[0] > 0 || e[1] <= 0 || e[0] + 54 * e[1] <= 0)
    return;
  passing++;
  if (e[2] >= 0)
    return; // A free extension contains the star plus pairs.
  for (auto &m : menus) {
    int sum = 0;
    for (int k : m)
      sum += k;
    if (e[0] + sum * e[1] <= 0 || e[0] + (sum - m[0]) * e[1] > 0)
      continue;
    trials++;
    bool pass = true;
    for (int k : m)
      if (e[0] + k * e[1] + (sum - k) * (e[1] + k * e[2]) > 0)
        pass = false;
    if (!pass)
      continue;
    for (int j = 0; j < 6 && pass; j++) {
      // Every factored ideal is an off or a free extension at some coordinate.
      int factors[5], n = 0;
      for (int k = 0; k < 6; k++)
        if (j != k)
          factors[n++] = m[k];
      Z a[32], b[32];
      for (int i = 0; i < 32; i++) {
        int v = 1;
        for (int k = 0; k < 5; k++)
          if (i >> k & 1)
            v *= factors[k];
        int l = __builtin_popcount(i);
        a[i] = v * e[l];
        b[i] = a[i] + m[j] * v * e[l + 1];
      }
      for (auto cut : cuts) {
        Z u = 0, v = 0;
        for (unsigned t = cut; t; t &= t - 1) {
          int k = __builtin_ctz(t);
          u += a[k];
          v += b[k];
        }
        if (u > 0 || v > 0) {
          pass = false;
          break;
        }
      }
    }
    if (!pass)
      continue;
    hits++;
    cout << "hit " << n;
    for (int k : m)
      cout << " " << k;
    for (int j : path)
      cout << " " << j;
    cout << "\n";
  }
}
int main() {
  int m, end, r;
  cin >> m >> end >> r;
  for (int i = 0; i < m; i++) {
    int c, b;
    cin >> c >> b;
    types.emplace_back(c, b);
  }
  cuts.resize(r);
  for (auto &a : cuts)
    cin >> a;
  array<int, 6> t;
  auto fill = [&](auto &self, int i, int k) -> void {
    if (i == 6) {
      menus.push_back(t);
      return;
    }
    for (int j = k; j <= 9; j++) {
      t[i] = j;
      self(self, i + 1, j);
    }
  };
  fill(fill, 0, 1);
  assert(menus.size() == 3003 && cuts.size() == 7580);
  for (int n = 6; n <= end; n++) {
    backgrounds = passing = hits = leaves = trials = 0;
    prepare(m, n);
    scan(n, 0, Poly{1}, 1);
    cout << n << " " << backgrounds << " " << leaves << " " << passing << " "
         << trials << " " << hits << endl;
  }
}
