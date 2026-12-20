// Directed search for the star ideal. Keep all backgrounds, including ties on
// price, in the denominator. The Python pass certifies all ideals
// independently.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Z = __int128_t;
using Poly = array<Z, 30>;
vector<pair<int, int>> types;
vector<int> path, first;
long long backgrounds = 0, passing = 0, hits = 0, leaves = 0;
Poly extend(const Poly &p, int r, int d) {
  Poly q = p;
  for (int j = 1; j < 30; j++)
    q[j] += (r - 1) * p[j - 1] + (j > 1 ? d * p[j - 2] : 0);
  return q;
}
const int M = 45;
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
    for (int remaining = 0; remaining <= n - 3; remaining++) {
      auto pair = extend(extend(p, 17, 1), 17, 1);
      auto triple = extend(pair, 17, 1);
      Z q = total * 324, s = q * 18;
      for (int j = n; j >= 0; j--) {
        s -= 2 * triple[n - j];
        q -= 2 * (j == n ? 0 : pair[n - j - 1]);
        lower[i][remaining][j] = s;
        upper[i][remaining][j] = s + 27 * q;
      }
      p = extend(p, r, c - r);
      total *= c;
      ways[i][remaining] = (remaining ? ways[i][remaining - 1] *
                                            (m - i + remaining - 1) / remaining
                                      : 1);
    }
  }
}
bool limit = false;
void scan(int n, int start, const Poly &p, Z total) {
  if (int(path.size()) + 3 < n) {
    if (limit) {
      int remaining = n - 3 - path.size();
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
  Z e[4], mass = total;
  Poly q = p;
  for (int j = 3; j >= 0; j--) {
    Z cap = 0;
    for (int i = 0; i <= n - j; i++)
      cap += q[i];
    e[j] = mass - 2 * cap;
    if (j) {
      q = extend(q, 17, 1);
      mass *= 18;
    }
  }
  if (e[0] > 0 || e[1] <= 0 || e[0] + 27 * e[1] <= 0)
    return;
  passing++;
  for (int x = 1; x <= 9; x++)
    for (int y = x; y <= 9; y++)
      for (int z = y; z <= 9; z++) {
        // The largest factored ideal excluding one coordinate has at most
        // y+z singleton weight. Check all remaining possibilities explicitly.
        if (e[0] + (x + y + z) * e[1] <= 0 || e[0] + (y + z) * e[1] > 0)
          continue;
        int k[] = {x, y, z};
        bool valid = true;
        for (int i = 0; i < 3; i++) {
          int u = k[i], v = k[(i + 1) % 3], w = k[(i + 2) % 3];
          if (e[0] + (u + v) * e[1] + u * v * e[2] > 0 ||
              e[0] + (u + v + w) * e[1] + u * (v + w) * e[2] > 0)
            valid = false;
        }
        if (!valid || e[0] + (x + y + z) * e[1] +
                              (x * y + y * z + x * z) * e[2] +
                              x * y * z * e[3] >
                          0)
          continue;
        hits++;
        if (first.empty()) {
          first = {x, y, z};
          first.insert(first.end(), path.begin(), path.end());
        }
      }
}
int main() {
  int c, r, mode;
  cin >> mode;
  limit = mode > 0;
  while (cin >> c >> r)
    types.emplace_back(c, r);
  for (int n = 3; n <= 14; n++) {
    backgrounds = passing = hits = leaves = 0;
    first.clear();
    if (limit)
      prepare(types.size(), n);
    scan(n, 0, Poly{1}, 1);
    cout << n << " " << backgrounds << " " << passing << " " << hits << " "
         << leaves;
    for (int v : first)
      cout << " " << v;
    cout << "\n";
  }
}
