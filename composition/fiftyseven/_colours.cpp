// Determinants of every signed balanced expansion of a cubic skeleton.
// Edges in the order of the input. Parallel incidences stay distinct.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using Long = long long;
struct Cell {
  int bit, flip;
};
constexpr int N = 24, D = 1 << 9;
struct Solver {
  int b, n, r = 0, c = 0;
  struct Row {
    int d = 0;
    Cell cell[3];
  } rows[N];
  array<int, D> T;
  vector<pair<int, int>> E;
  int color;
  int chord[32], count = 0;
  long long cases[D + 1]{}, odd[D + 1]{};
  vector<int> first[D + 1];
  Long total = 0, signedgraphs = 0;
  explicit Solver(int b) : b(b), n(2 * b - 2) {}
  void add(int i, int j, int h) {
    assert(i >= 0 && i < r && j >= 0 && j < c && rows[i].d < 3);
    rows[i].cell[rows[i].d++] = {1 << j, h};
  }
  void sum(int k, int used, int sign, int word) {
    if (k == r) {
      assert(!T[word]);
      T[word] = sign;
      ++count;
      return;
    }
    const Row &u = rows[k];
    for (int t = 0; t < u.d; ++t) {
      auto [bit, v] = u.cell[t];
      if (!(used & bit)) {
        int parity = __builtin_parity(unsigned(used & (bit - 1)));
        sum(k + 1, used | bit, parity ? -sign : sign, word ^ v);
      }
    }
  }
  void price(int m) {
    color = m;
    r = c = 0;
    int a[N];
    for (int k = 0; k < n; ++k)
      a[k] = ((m >> k & 1) ? r++ : c++);
    for (auto &row : rows)
      row.d = 0;
    for (int k = 0; k < int(E.size()); ++k) {
      auto [u, v] = E[k];
      int x = a[u], y = a[v];
      if (m >> u & 1) {
        if (m >> v & 1) {
          ++c;
          add(x, c - 1, chord[k]);
          add(y, c - 1, 0);
        } else
          add(x, y, chord[k]);
      } else if (m >> v & 1)
        add(y, x, chord[k]);
      else {
        ++r;
        add(r - 1, x, chord[k]);
        add(r - 1, y, 0);
      }
    }
    assert(r == c && r <= N);
    int q = 1 << b;
    fill(T.begin(), T.begin() + q, 0);
    // A row permutation and counting non-inversions can at most
    // change the common sign. Only the absolute values matter.
    for (int i = b - 1; i < r; ++i)
      swap(rows[i - (b - 1)], rows[i]);
    count = 0;
    sum(0, 0, 1, 0);
    if (count & 1)
      ++odd[count];
    ++signedgraphs;
    for (int i = 1; i < q; i *= 2)
      for (int j = 0; j < q; j += 2 * i)
        for (int k = j; k < j + i; ++k) {
          int x = T[k], y = T[k + i];
          T[k] = x + y;
          T[k + i] = x - y;
        }
    for (int k = 0; k < q; ++k) {
      int d = abs(T[k]);
      if (!cases[d]++) {
        int mask = 0;
        for (int i = 0; i < int(E.size()); ++i)
          if (chord[i] & k)
            mask |= 1 << i;
        first[d] = {color, mask, count};
        for (auto [u, v] : E) {
          first[d].push_back(u);
          first[d].push_back(v);
        }
      }
    }
  }
  // Discard a presentation only upon seeing a strictly smaller adjacency
  // list of this very multigraph. First discovery, with repetitions first,
  // always contains a lexicographic minimum.
  struct Adj {
    int d = 0;
    array<int, 3> list;
  };
  Adj adj[N];
  bool smaller(int i, int k, array<int, N> num, array<int, N> order) {
    if (i == n)
      return false;
    assert(i < k);
    const auto &nb = adj[order[i]].list;
    array<int, 3> fresh{};
    int m = 0, prev = -1;
    for (int a : nb) {
      if (a != prev && num[a] < 0)
        fresh[m++] = a;
      prev = a;
    }
    do {
      for (int j = 0; j < m; ++j)
        num[fresh[j]] = k + j, order[k + j] = fresh[j];
      array<int, 3> e = {num[nb[0]], num[nb[1]], num[nb[2]]};
      sort(e.begin(), e.end());
      if (e < adj[i].list ||
          (e == adj[i].list && smaller(i + 1, k + m, num, order)))
        return true;
    } while (next_permutation(fresh.begin(), fresh.begin() + m));
    return false;
  }
  bool skip() {
    for (int i = 0; i < n; ++i)
      adj[i].d = 0;
    for (auto [u, v] : E) {
      adj[u].list[adj[u].d++] = v;
      adj[v].list[adj[v].d++] = u;
    }
    for (int i = 0; i < n; ++i) {
      assert(is_sorted(adj[i].list.begin(), adj[i].list.end()));
      array<int, N> numbers, order{};
      numbers.fill(-1);
      numbers[i] = 0;
      order[0] = i;
      if (smaller(0, 1, numbers, order))
        return true;
    }
    for (int k = 0; k < int(E.size()); ++k) {
      int seen = 1, prior;
      do {
        prior = seen;
        for (int j = 0; j < int(E.size()); ++j) {
          auto [x, y] = E[j];
          int e = (1 << x) | (1 << y);
          if (j != k && (e & seen))
            seen |= e;
        }
      } while (prior != seen);
      if (seen + 1 != (1 << n))
        return true;
    }
    return false;
  }
  void solve() {
    int seen = 1, bit = 1, adj[N] = {};
    for (int i = 0; i < int(E.size()); ++i) {
      auto [x, y] = E[i];
      assert(0 <= x && x < y && y < n && (seen >> x & 1));
      chord[i] = 0;
      if (seen >> y & 1) {
        chord[i] = bit;
        bit *= 2;
      } else
        seen |= 1 << y;
      ++adj[x];
      ++adj[y];
    }
    for (int i = 0; i < n; ++i)
      assert(adj[i] == 3);
    assert(bit == (1 << b));
    ++total;
    for (int mask = 1; mask < (1 << n); mask += 2)
      if (__builtin_popcount(mask) == b - 1)
        price(mask);
  }
  void print() {
    cout << "cores " << total << " " << signedgraphs << "\n";
    for (int i = 0; i <= 1 << b; ++i) {
      if (odd[i])
        cout << "odd " << i << " " << odd[i] << "\n";
      if (cases[i]) {
        cout << "det " << i << " " << cases[i];
        for (auto y : first[i])
          cout << " " << y;
        cout << "\n";
      }
    }
  }
};
int main(int argc, char **argv) {
  assert(argc == 2);
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int b = atoi(argv[1]);
  assert(b >= 2 && b <= 9);
  Solver s(b);
  int u, v;
  while (cin >> u >> v) {
    s.E.emplace_back(u, v);
    while (int(s.E.size()) < 3 * b - 3) {
      cin >> u >> v;
      assert(cin);
      s.E.emplace_back(u, v);
    }
    if (b <= 6 || !s.skip())
      s.solve();
    s.E.clear();
  }
  s.print();
}
