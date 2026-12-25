// Canonical stock moves. Each term packs three unsigned factor IDs
// plus one bit for the overall sign. Columns ignore all signs.
#pragma once

#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <utility>
#include <vector>

namespace loans {
using namespace std;
using Id = int;
constexpr Id neg = 1 << 21;
Id col[81], add[162][162];
vector<pair<int, int>> spl[162];
struct Move {
  int n;
  Id a, b, c;
};
Move seq[16];
bool protect[1 << 22] = {};
int column(Id t) {
  return col[t & 127] | (col[t >> 7 & 127] << 9) | (col[t >> 14 & 127] << 18);
}
int fac(Id t, int j) { return (t >> (7 * j) & 127) + 81 * (t >> 21); }
int repl(Id t, int j, int h) {
  return ((t & (neg - 1)) & ~(127 << (7 * j))) | ((h % 81) << (7 * j)) |
         (h / 81 << 21);
}
Id join(Id x, Id y) {
  int u = (x ^ y) & (neg - 1);
  if (!u)
    return -1;
  int j = __builtin_ctz(u) / 7;
  if (u >> (7 * j + 7))
    return -1;
  int z = add[fac(x, j)][fac(y, j)];
  return z < 0 ? -1 : repl(x, j, z);
}

// Store both sorted lists, living terms then the outstanding multiset.
// There are at most 33 terms plus debts at any fixed prefix.
struct State {
  int k = 0, n = 0, m = 0;
  Id v[34] = {};
  bool has(Id x) const { return find(v, v + n, x) != v + n; }
  bool owes(Id x) const { return find(v + n, v + n + m, x) != v + n + m; }
  void erase(Id x) {
    auto it = find(v, v + n, x);
    assert(it != v + n);
    move(it + 1, v + n + m, it);
    n--;
  }
  void insert(Id x) {
    auto it = lower_bound(v, v + n, x);
    assert(n + m < 34 && (it == v + n || *it != x));
    move_backward(it, v + n + m, v + n + m + 1);
    *it = x;
    n++;
  }
  void close(Id x) {
    auto it = find(v + n, v + n + m, x);
    assert(it != v + n + m);
    move(it + 1, v + n + m, it);
    m--;
  }
  void open(Id x) {
    auto it = lower_bound(v + n, v + n + m, x);
    assert(n + m < 34);
    move_backward(it, v + n + m, v + n + m + 1);
    *it = x;
    m++;
  }
  bool blocked(Id x, Id a, Id b = -1) const {
    for (int i = 0; i < n; i++)
      if (v[i] != a && v[i] != b && column(x) == column(v[i]))
        return true;
    return false;
  }
  bool missing(Move t) const { return !has(t.a) || (t.n == 2 && !has(t.b)); }
  void act(Move t) {
    erase(t.a);
    if (t.n == 2)
      erase(t.b);
    else
      insert(t.b);
    insert(t.c);
  }
  void step() {
    while (k < 16) {
      Move t = seq[k];
      if (missing(t) || blocked(t.c, t.a, t.n == 2 ? t.b : -1) ||
          (t.n == 1 && blocked(t.b, t.a)))
        break;
      act(t);
      k++;
    }
  }
  template <class F> void branches(bool extra, F visit) const {
    if (extra && k < 16 && missing(seq[k])) {
      Move y = seq[k];
      int available[34];
      int l = 0;
      for (int j = 0; j < n; j++) {
        int x = v[j];
        if (protect[x] || owes(x) || x == y.a || (y.n == 2 && x == y.b))
          continue;
        for (int i = 0; i < l; i++) {
          int a = available[i];
          int u = join(a, x);
          if (u < 0 || blocked(u, x, a))
            continue;
          Move z = {2, a, x, u};
          State t = *this;
          t.act(z);
          t.open(u);
          visit(t, z);
        }
        available[l++] = x;
      }
    }
    for (int j = n; j < n + m; j++) {
      int x = v[j];
      if ((j != n && x == v[j - 1]) || !has(x))
        continue;
      for (int r = 0; r < 3; r++)
        for (auto [a, b] : spl[fac(x, r)]) {
          int h = repl(x, r, a), q = repl(x, r, b);
          if (protect[h] || protect[q] || column(h) == column(q) ||
              blocked(h, x) || blocked(q, x))
            continue;
          Move z = {1, x, h, q};
          State t = *this;
          t.close(x);
          t.act(z);
          visit(t, z);
        }
    }
  }
};
State first;
int start;
Move loan;

void setup() {
  cin >> first.n;
  for (int j = 0; j < first.n; j++)
    cin >> first.v[j];
  int u, v;
  cin >> u;
  while (u--) {
    cin >> v;
    protect[v] = true;
  }
  loan.n = 2;
  cin >> start >> loan.a >> loan.b >> loan.c;
  for (auto &t : seq) {
    cin >> t.n >> t.a >> t.b >> t.c;
  }
  using Vec = array<int, 9>;
  Vec F[162];
  map<Vec, int> idx;
  for (int i = 0; i < 162; i++) {
    for (int j = 0; j < 9; j++) {
      cin >> F[i][j];
      if (i < 81 && F[i][j] != 0)
        col[i] |= 1 << j;
    }
    idx[F[i]] = i;
  }
  assert(cin && idx.size() == 162);
  for (auto t : seq)
    assert(t.n == 2 || column(t.b) != column(t.c));
  for (int x = 0; x < 162; x++)
    for (int y = 0; y < 162; y++) {
      Vec b;
      for (int i = 0; i < 9; i++)
        b[i] = F[x][i] + F[y][i];
      add[x][y] = idx.count(b) ? idx[b] : -1;
      if (x < y && add[x][y] >= 0)
        spl[add[x][y]].push_back({x, y});
    }
  first.step();
  assert(first.k == start);
  first.act(loan);
  first.open(loan.c);
  first.step();
}

// Positive terminal demands common to all ways to serve a suffix.
vector<pair<int, int>> deficit[17];
void initD() {
  map<int, int> D;
  for (int k = 15; k >= 0; k--) {
    auto t = seq[k];
    D[t.a]++;
    D[t.c]--;
    D[t.b] += (t.n == 2 ? 1 : -1);
    for (auto [x, v] : D)
      if (v > 0)
        deficit[k].push_back({x, v});
  }
}

// Necessary coverage. A debt can pay x only by splitting as (x,v-x).
// A future loan may pay any one term or any compatible pair. If it
// pays a requested partner too, take both without loss.
bool fit(int *R, int l, int *debt, int m, int rem) {
  if (l <= rem)
    return true;
  if (l > 2 * (rem + m))
    return false;
  int x = R[l - 1];
  for (int j = 0; j < m; j++) {
    int y = join(debt[j], x ^ neg);
    if (y < 0)
      continue;
    swap(debt[j], debt[m - 1]);
    int u = 0;
    for (; u < l - 1; u++)
      if (R[u] == y)
        break;
    if (u < l - 1)
      swap(R[l - 2], R[u]);
    bool ok = fit(R, l - 1 - (u < l - 1), debt, m - 1, rem);
    if (u < l - 1)
      swap(R[l - 2], R[u]);
    swap(debt[j], debt[m - 1]);
    if (ok)
      return true;
  }
  if (rem == 0)
    return false;
  for (int j = 0; j < l - 1; j++)
    if (join(x, R[j]) >= 0) {
      swap(R[j], R[l - 2]);
      bool ok = fit(R, l - 2, debt, m, rem - 1);
      swap(R[j], R[l - 2]);
      if (ok)
        return true;
    }
  return fit(R, l - 1, debt, m, rem - 1);
}
bool possible(const State &t, int rem) {
  int R[70], debt[34];
  int l = 0;
  copy(t.v + t.n, t.v + t.n + t.m, debt);
  for (auto [x, v] : deficit[t.k]) {
    int need = v - t.has(x) + count(debt, debt + t.m, x);
    for (int j = 0; j < need; j++)
      R[l++] = x;
  }
  return fit(R, l, debt, t.m, rem);
}

void write(int k, Move z) {
  cout << k << " " << z.n << " " << z.a << " " << z.b << " " << z.c << "\n";
}
} // namespace loans
