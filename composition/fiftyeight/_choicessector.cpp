// Four cuts simultaneously against four-terminal Steiner trees.
// A clade consists of a Cartesian product with a single extra corner edge.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Z = unsigned;
constexpr int N = 32768;
constexpr Z M = 65535;
constexpr Z one = 1 << 16;
inline Z add(Z a, Z b) { return ((a & ~M) + (b & ~M)) | (a & b & M); }
inline Z best(Z a, Z b) { return ((a ^ b) >> 16) ? min(a, b) : a | b; }
struct Node {
  int n, k;
  Z fee;
  vector<Z> low, high, cost[3];
};
using D = array<Z, N>;
alignas(64) D tab[8], tmp;
struct Side {
  int atoms = 0;
  vector<Node> nodes;
  vector<int> order;
  // Determine the two maximal proper clades within a nontrivial parent.
  static pair<int, int> children(int S, const vector<int> &L) {
    int a = 0;
    for (int q : L)
      if ((q & S) == q && q != S &&
          popcount(unsigned(q)) > popcount(unsigned(a)))
        a = q;
    int b = a ^ S;
    assert(a && b && find(L.begin(), L.end(), b) != L.end());
    return {a, b};
  }
  static Z price(int i, int q) {
    if (i >= 3 && i != q)
      return M | one;
    if (i == q)
      i = 3;
    Z mask = 0;
    for (int j = 0; j < 16; ++j)
      if (!(j >> i & 1))
        mask |= 1u << j;
    return mask | one;
  }
  void build(int S, int q, const vector<int> &L, const array<int, 3> &p) {
    int k = atoms;
    auto pos = find(L.begin(), L.end(), S);
    assert(pos != L.end());
    Z edge = price(pos - L.begin(), q);
    if (popcount(unsigned(S)) == 1) {
      Node v{2, k, edge};
      v.low = {M, edge};
      v.high = {edge, M};
      for (int i = 0; i < 3; i++)
        v.cost[i] = (p[i] & S) ? v.high : v.low;
      nodes.push_back(move(v));
      order.push_back(S);
      atoms++;
      return;
    }
    auto [A, B] = children(S, L);
    build(A, q, L, p);
    int j = nodes.size() - 1;
    build(B, q, L, p);
    const auto &a = nodes[j], &b = nodes.back();
    Node v{a.n * b.n, k, edge};
    v.low.resize(v.n);
    v.high.resize(v.n);
    for (auto &c : v.cost)
      c.resize(v.n);
    for (int i = 0; i < v.n; ++i) {
      int l = i % a.n, r = i / a.n;
      Z lo = add(a.low[l], b.low[r]), hi = add(a.high[l], b.high[r]);
      v.low[i] = best(lo, add(edge, hi));
      v.high[i] = best(hi, add(edge, lo));
      for (int h = 0; h < 3; ++h) {
        const auto &f = a.cost[h], &g = b.cost[h];
        Z s = add(f[l], g[r]);
        s = best(s, add(add(f.front(), g.front()), add(edge, hi)));
        s = best(s, add(add(f.back(), g.back()), add(edge, lo)));
        v.cost[h][i] = s;
      }
    }
    nodes.push_back(move(v));
  }
  // With the descendants closed exactly, only paths through the
  // new bridge can improve the cost or add an avoided subset.
  void close(Z *a) {
    for (auto &v : nodes) {
      int s = 1 << v.k, m = v.n * s;
      if (v.n == 2) {
        for (int p = 0; p < N; p += m) {
          Z *lo = a + p, *hi = lo + s;
          for (int i = 0; i < s; i++) {
            Z x = lo[i], y = hi[i];
            lo[i] = best(x, add(y, v.fee));
            hi[i] = best(y, add(x, v.fee));
          }
        }
      } else if (s < 8) {
        for (int p = 0; p < N; p += m)
          for (int j = 0; j < s; j++) {
            Z *t = a + p + j;
            Z x = t[0], y = t[m - s];
            if ((x >> 16) == (y >> 16))
              continue;
            Z e = add(min(x, y), v.fee);
            const Z *c = x < y ? v.high.data() : v.low.data();
            for (int i = 0; i < v.n; i++)
              t[i * s] = best(t[i * s], add(e, c[i]));
          }
      } else {
        for (int p = 0; p < N; p += m) {
          Z *t = a + p;
          // Either corner may be closer in each outer lane.
          for (int i = 0; i < v.n; ++i) {
            Z A = add(v.fee, v.high[i]), B = add(v.fee, v.low[i]);
            for (int j = 0; j < s; ++j) {
              Z x = t[j], y = t[m - s + j];
              t[i * s + j] = best(t[i * s + j], best(add(x, A), add(y, B)));
            }
          }
        }
      }
    }
  }
};
inline int norm16(int i) { return min(i, i ^ 65535); }
void turn(const D &src, D &dst, int n) {
  int m = 65536 / n;
  for (int j = 0; j < n / 2; j++) {
    for (int i = 0; i < m / 2; i++)
      dst[j * m + i] = src[i * n + j];
    for (int i = m / 2; i < m; i++)
      dst[j * m + i] = src[(m - i) * n - j - 1];
  }
}
D solve(const vector<int> &L, int p, int q, int id) {
  Side x, y;
  auto [A, B] = Side::children(65535, L);
  x.build(A, id, L, {0, p, q});
  y.build(B, id, L, {0, p, q});
  int n = 1 << x.atoms, m = 1 << y.atoms;
  assert(n * m == 65536);
  for (int h = 0; h < 3; ++h) {
    auto &a = x.nodes.back().cost[h], &b = y.nodes.back().cost[h];
    for (int j = 0; j < m / 2; j++)
      for (int i = 0; i < n; ++i)
        tab[1 << h][j * n + i] =
            best(add(a[i], b[j]), add(a[n - 1 - i], b[m - 1 - j]));
  }
  for (int s : {3, 5, 6, 7}) {
    for (int i = 0; i < N; i++) {
      if (s != 7) {
        int k = s & -s;
        tab[s][i] = add(tab[k][i], tab[s - k][i]);
      } else
        tab[s][i] =
            best(add(tab[1][i], tab[6][i]),
                 best(add(tab[2][i], tab[5][i]), add(tab[4][i], tab[3][i])));
    }
    x.close(tab[s].data());
    turn(tab[s], tmp, n);
    y.close(tmp.data());
    turn(tmp, tab[s], m);
  }
  vector<int> order = x.order;
  order.insert(order.end(), y.order.begin(), y.order.end());
  D t;
  array<int, N> index = {};
  for (int i = 1; i < N; ++i)
    index[i] = index[i & (i - 1)] | order[countr_zero(unsigned(i))];
  for (int i = 0; i < N; ++i)
    t[norm16(index[i])] = tab[7][i];
  return t;
}
int main() {
  int p, q, j;
  while (cin >> p >> q >> j) {
    vector<int> L(30), R(30);
    for (auto &z : L)
      cin >> z;
    for (auto &z : R)
      cin >> z;
    assert(j >= 3 && j < 30 && L[j] == R[j]);
    auto a = solve(L, p, q, j), b = solve(R, p, q, j);
    int h = 0, common = 0, value = 0;
    auto least = [](Z z) {
      int val = 5;
      for (unsigned i = 1; i < 16; ++i)
        if (!(z >> i & 1))
          val = min(val, popcount(i));
      return val == 5 ? 0 : val;
    };
    for (int x = 0; x < N; x++)
      if (popcount(unsigned(x ^ p)) == 8 && popcount(unsigned(x ^ q)) == 8) {
        if ((a[x] >> 16) != (b[x] >> 16))
          continue;
        ++h;
        assert((a[x] & 8) == (b[x] & 8));
        if (a[x] & 8)
          common++;
        value += least(a[x]) - least(b[x]);
      }
    cout << h << " " << common << " " << value << endl;
  }
}
