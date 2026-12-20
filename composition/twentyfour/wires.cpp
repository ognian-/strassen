// Directed search for the star ideal. Keep all backgrounds, including ties on
// price, in the denominator. The Python pass certifies all ideals
// independently.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Z = __int128_t;
using Poly = array<Z, 34>;
vector<pair<int, int>> types;
vector<int> path;
long long backgrounds = 0, passing = 0, hits = 0, leaves = 0;
Poly extend(const Poly &p, int r, int d) {
  Poly q = p;
  for (int j = 1; j < 34; j++)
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
    for (int remaining = 0; remaining <= n - 5; remaining++) {
      auto pair = extend(extend(extend(extend(p, 17, 1), 17, 1), 17, 1), 17, 1);
      auto triple = extend(pair, 17, 1);
      Z q = total * 104976, s = q * 18;
      for (int j = n; j >= 0; j--) {
        s -= 2 * triple[n - j];
        q -= 2 * (j == n ? 0 : pair[n - j - 1]);
        lower[i][remaining][j] = s;
        upper[i][remaining][j] = s + 45 * q;
      }
      p = extend(p, r, c - r);
      total *= c;
      ways[i][remaining] = (remaining ? ways[i][remaining - 1] *
                                            (m - i + remaining - 1) / remaining
                                      : 1);
    }
  }
}
struct Plan {
  array<int, 5> count;
  vector<array<int, 6>> cuts;
};
vector<Plan> menus;
bool limit = true;
void scan(int n, int start, const Poly &p, Z total) {
  if (int(path.size()) + 5 < n) {
    if (limit) {
      int remaining = n - 5 - path.size();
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
  Z e[6], mass = total;
  Poly q = p;
  for (int j = 5; j >= 0; j--) {
    Z cap = 0;
    for (int i = 0; i <= n - j; i++)
      cap += q[i];
    e[j] = mass - 2 * cap;
    if (j) {
      q = extend(q, 17, 1);
      mass *= 18;
    }
  }
  if (e[0] > 0 || e[1] <= 0 || e[0] + 45 * e[1] <= 0)
    return;
  passing++;
  if (e[2] >= 0)
    return; // A free extension contains the star plus pairs.
  for (auto &m : menus) {
    auto [x, y, z, w, t] = m.count;
    if (e[0] + (x + y + z + w + t) * e[1] <= 0 ||
        e[0] + (y + z + w + t) * e[1] > 0)
      continue;
    bool ok = true;
    for (auto &a : m.cuts) {
      Z v = e[0];
      for (int i = 1; i <= 5; i++)
        v += a[i] * e[i];
      if (v > 0) {
        ok = false;
        break;
      }
    }
    if (!ok)
      continue;
    hits++;
    cout << "hit " << n << " " << x << " " << y << " " << z << " " << w << " "
         << t;
    for (int id : path)
      cout << " " << id;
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
  vector<unsigned> facts(r);
  for (auto &a : facts)
    cin >> a;
  for (int x = 1; x <= 9; x++)
    for (int y = x; y <= 9; y++)
      for (int z = y; z <= 9; z++)
        for (int w = z; w <= 9; w++)
          for (int t = w; t <= 9; t++) {
            Plan p{{x, y, z, w, t}, {}};
            for (unsigned f : facts) {
              array<int, 6> a = {};
              for (int i = 0; i < 32; i++)
                if (f >> i & 1) {
                  int k = 1;
                  for (int j = 0; j < 5; j++)
                    if (i >> j & 1)
                      k *= p.count[j];
                  a[__builtin_popcount(i)] += k;
                }
              p.cuts.push_back(a);
            }
            menus.push_back(p);
          }
  for (int n = 5; n <= end; n++) {
    backgrounds = passing = hits = leaves = 0;

    prepare(m, n);
    scan(n, 0, Poly{1}, 1);
    cout << n << " " << backgrounds << " " << leaves << " " << passing << " "
         << hits;

    cout << endl;
  }
}
