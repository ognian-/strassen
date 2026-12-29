// Constructor only. All certificates checked on physical lists in Python.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
using bits = uint64_t;
struct Edge {
  int a, b;
};
struct Query {
  int i;
  Edge e;
};
int k;
bits bit(int i) { return bits(1) << i; }
constexpr bits even = 0x5555555555555555ULL;
int charge(bits m) {
  return 2 * __builtin_popcountll(m & even) - __builtin_popcountll(m);
}
bool legal(vector<Edge> &w, Edge e) {
  int n = w.size();
  if (n >= k)
    return false;
  bool chain = e.b - e.a == 1;
  for (Edge z : w) {
    if (z.a == e.a && z.b == e.b)
      return false;
    chain = chain && z.b == z.a + 1;
  }
  if (chain)
    return true;
  bits group[63];
  for (int skip = n; skip >= 0; --skip) {
    for (int i = 0; i <= k; i++)
      group[i] = bit(i);
    for (int i = 0; i <= n; ++i)
      if (i != skip) {
        Edge h = i == n ? e : w[i];
        bits A = group[h.a], B = group[h.b], C = A | B;
        if (A == B)
          return false;
        for (bits x = C; x; x &= x - 1)
          group[__builtin_ctzll(x)] = C;
      }
    Edge h = skip == n ? e : w[skip];
    bits P = group[0], Q = group[k], U = group[h.a], V = group[h.b];
    if (P == Q || U == V)
      return false;
    bits rest = (bit(k + 1) - 1) & ~(P | Q | U | V);
    bits dp = bit(k / 2);
    while (rest) {
      bits C = group[__builtin_ctzll(rest)];
      int z = charge(C);
      dp |= z >= 0 ? dp << z : dp >> -z;
      rest ^= C;
    }
    bool ok = false;
    for (int j = 0; j < 2; ++j) {
      if (U != Q && V != P) {
        int z = charge(P | U);
        if (dp & (bit(k / 2 - z) | bit(k / 2 + 1 - z)))
          ok = true;
      }
      swap(U, V);
    }
    if (!ok)
      return false;
  }
  return true;
}
int main() {
  int n, m, banks;
  while (cin >> n >> m >> banks >> k) {
    assert(k % 2 == 0 && k <= 60);
    vector<vector<int>> inc(n);
    vector<int> fixed(n);
    for (int &a : fixed)
      cin >> a;
    for (int r = 0; r < m; r++) {
      int t;
      cin >> t;
      while (t--) {
        int j;
        cin >> j;
        assert(j >= 0 && j < n);
        inc[j].push_back(r);
      }
    }
    int start, steps, mode;
    cin >> start >> steps >> mode;
    vector<Query> queries;
    for (int d = 1; d < k; d += 2)
      for (int b = 0; b < banks; b++)
        for (int a = 0; a + d <= k; ++a)
          queries.push_back({b, {a, a + d}});
    int nc = banks * k;
    for (int t = start; t < start + steps; t++) {
      vector<vector<Edge>> rows(m * banks);
      vector<int> order(n), result(n, -1), names(nc);
      iota(order.begin(), order.end(), 0);
      iota(names.begin(), names.end(), 0);
      if (mode & 1)
        stable_sort(order.begin(), order.end(), [&](int a, int b) {
          return fixed[a] > -1 && fixed[b] < 0;
        });
      mt19937 gen(t);
      if (t)
        for (int i = nc - 1; i > 0; --i)
          swap(names[i], names[gen() % (i + 1)]);
      int h = 0;
      for (int j : order) {
        int anchor = (mode & 1) && fixed[j] >= 0 ? names[fixed[j]] : -1;
        for (int p = 0; p < int(queries.size()); ++p) {
          int q = p;
          if (anchor >= 0) {
            if (p)
              break;
            q = anchor;
          } else if (p < nc) {
            if (mode & 2)
              q = names[(p + 17 * j) % nc];
            else
              q = names[p];
          }
          Query a = queries[q];
          bool valid = true;
          for (int i : inc[j])
            if (!legal(rows[i * banks + a.i], a.e)) {
              valid = false;
              break;
            }
          if (valid) {
            result[j] = q;
            for (int i : inc[j])
              rows[i * banks + a.i].push_back(a.e);
            ++h;
            break;
          }
        }
        if (result[j] < 0)
          break;
      }
      cout << "s " << t << " " << h << " " << n << "\n";
      if (h == n) {
        cout << "w";
        for (int q : result)
          cout << " " << q;
        cout << "\n";
        cout.flush();
        break;
      }
      cout.flush();
    }
  }
}
