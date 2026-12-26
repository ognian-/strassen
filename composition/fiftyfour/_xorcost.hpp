#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <tuple>
#include <vector>
using namespace std;
// Each distinct demanded form costs one gate. Close under all required
// gates before branching on a single optional intermediate.
struct Table {
  int want[16], n = 0;
  int L[48];
  int have[512] = {};
  int used = 0;

  void push(int t) {
    assert(!have[t]);
    have[t] = true;
    L[used++] = t;
  }
  void shrink(int u) {
    while (used > u)
      have[L[--used]] = false;
  }
  bool close() {
    while (true) {
      bool more = false;
      bool need = false;
      for (int j = 0; j < n; j++) {
        int t = want[j];
        if (have[t])
          continue;
        need = true;
        for (int l = 0; l < used; l++)
          if (have[t ^ L[l]]) {
            push(t);
            more = true;
            break;
          }
      }
      if (!more)
        return !need;
    }
  }
  bool search(int helpers) {

    if (close())
      return true;
    if (!helpers)
      return false;
    int m = used;
    int K[512], v = 0;
    uint8_t status[512] = {};
    if (helpers == 1) {
      for (int i = 0; i < n; i++)
        if (!have[want[i]])
          for (int j = 0; j < m; j++)
            status[L[j] ^ want[i]] = 1;
    }
    for (int i = 1; i < m; i++)
      for (int j = 0; j < i; j++) {
        int y = L[i] ^ L[j];
        if (have[y] || status[y] == 2 || (helpers == 1 && !status[y]))
          continue;
        status[y] = 2;
        K[v++] = y;
      }
    for (int i = 0; i < v; i++) {
      int y = K[i];
      push(y);
      if (search(helpers - 1))
        return true;
      shrink(m);
    }
    return false;
  }
  int solve(int k) {
    for (int i = 0; i < 9; i++)
      push(1 << i);
    for (int i = 0; i <= k; i++) {
      shrink(9);
      if (search(i))
        return i;
    }
    return k + 1;
  }
};
// If every sum is disjoint, all operands have smaller support. Select
// missing inputs to a required sum without specifying any execution order.
struct Disjoint {
  bool have[512] = {};
  vector<int> all;
  bool split(int extra) {
    int need = 9999, pick = 0;
    for (int t : all) {
      if (!(t & (t - 1)))
        continue;
      int n = 0;
      bool ok = false;
      for (int x = (t - 1) & t; x > (t ^ x); x = (x - 1) & t) {
        int d = !have[x] + !have[x ^ t];
        if (!d) {
          ok = true;
          break;
        }
        if (d <= extra)
          n++;
      }
      if (ok)
        continue;
      if (!n)
        return false;
      if (n < need) {
        pick = t;
        need = n;
      }
    }
    if (!pick)
      return true;
    int m = all.size();
    for (int k = 1; k <= min(2, extra); k++)
      for (int x = (pick - 1) & pick; x > (x ^ pick); x = (x - 1) & pick) {
        if (int(!have[x]) + int(!have[x ^ pick]) != k)
          continue;
        for (int y : {x, x ^ pick})
          if (!have[y]) {
            all.push_back(y);
            have[y] = true;
          }
        if (split(extra - k))
          return true;
        while (int(all.size()) > m) {
          have[all.back()] = false;
          all.pop_back();
        }
      }
    return false;
  }
  int solve(const vector<int> &t, int k) {
    all = t;
    for (int i = 0; i < 9; i++)
      have[1 << i] = true;
    for (int a : t)
      have[a] = true;
    for (int j = 0; j <= k; j++)
      if (split(j))
        return j;
    return k + 1;
  }
};
using Pair = array<int, 2>;
using Code = array<int, 3>;
using Base = array<Pair, 3>;
using T = array<int, 16>;
using Row = __uint128_t;
Row target[9], spread[512][512];
int v;
struct Price {
  vector<int> t;
  int lower = 0, separated = 0;
  vector<int> safe, cert;
  bool exact = false;
  void check(int k) {
    if (exact || lower > k)
      return;
    Table A;
    A.n = t.size();
    copy(t.begin(), t.end(), A.want);
    int a = A.solve(k);
    exact = a <= k;
    if (exact)
      cert.assign(A.L + 9, A.L + A.used);
    lower = a;
  }
  int cost() const { return t.size() + lower; }
};
vector<Price> fees;
map<vector<int>, int> identify;
struct trial {
  T word;
  int group;
  Code id;
  int raw;
  int family;
  bool old;
  int bound() const {
    return fees[id[0]].cost() + fees[id[1]].cost() + fees[id[2]].cost();
  }
  int disjoint() const {
    int n = 0;
    for (int u : id)
      n += fees[u].separated + fees[u].t.size();
    return n;
  }
  bool exact() const {
    return fees[id[0]].exact && fees[id[1]].exact && fees[id[2]].exact;
  }
  bool operator<(const trial &b) const {
    return tie(word, group) < tie(b.word, b.group);
  }
};
vector<trial> tests;
int row, cases;
int code(int x, Pair a) {
  int y = a[0], z = a[1];
  assert(x > 0 && x < 512 && y > 0 && y < 512 && z > 0 && z < 256);
  return x | (y << 9) | (z << 18);
}
void note(T t, int g, int family, bool old) {
  Row U[9] = {};
  int raw = -48;
  array<array<int, 16>, 3> col;
  Code size = {}, id;
  sort(t.begin(), t.end());
  for (int q : t) {
    raw += popcount(unsigned(q));
    int x = q & 511, y = q >> 9 & 511, z = q >> 18;
    for (int p = x; p; p &= p - 1)
      U[__builtin_ctz(p)] ^= spread[y][z];
    for (int c = 0; c < 3; c++) {
      int u = (q >> (9 * c)) & 511;
      if (u & (u - 1))
        col[c][size[c]++] = u;
    }
  }
  // Reconstruct all slices before computing any circuit prices.
  assert(equal(U, U + 9, target));
  for (int c = 0; c < 3; c++) {
    vector<int> a(col[c].begin(), col[c].begin() + size[c]);
    sort(a.begin(), a.end());
    a.erase(unique(a.begin(), a.end()), a.end());
    auto [it, ok] = identify.try_emplace(a, fees.size());
    if (ok) {
      fees.emplace_back();
      fees.back().t = a;
    }
    id[c] = it->second;
  }
  tests.push_back({t, g, id, raw, family, old});
}

void read_target() {
  for (auto &q : target)
    for (int i = 0; i < 9; i++) {
      int x;
      cin >> x;
      q |= Row(x) << (9 * i);
    }
  for (int x = 1; x < 512; x++)
    for (int z = 1; z < 512; z++)
      spread[x][z] = spread[x & (x - 1)][z] | Row(z) << (9 * __builtin_ctz(x));
}
// Refine until every candidate at a chart minimum has an exact price.
// Other profiles retain valid lower bounds.
void resolve(vector<vector<int>> &groups) {
  for (auto &f : fees)
    f.check(2);
  for (;;) {
    set<int> refine;
    int k = 99;
    for (auto &P : groups) {
      int best = 99;
      for (int i : P)
        best = min(best, tests[i].bound());
      for (int i : P)
        if (tests[i].bound() == best) {
          for (int u : tests[i].id)
            if (!fees[u].exact) {
              refine.insert(u);
              k = min(k, fees[u].lower);
            }
        }
    }
    if (refine.empty())
      return;
    assert(k <= 8);
    for (int i : refine)
      if (fees[i].lower == k)
        fees[i].check(k);
  }
}
Code val(const trial &t) { return {t.raw, t.disjoint(), t.bound()}; }
template <class A> void print(const A &u) {
  for (auto x : u)
    cout << " " << x;
}

void price(vector<vector<int>> &peers) {
  for (auto &f : fees) {
    Disjoint D;
    f.separated = D.solve(f.t, 16);
    assert(f.separated <= 16);
    sort(D.all.begin(), D.all.end(), [](int a, int b) {
      return make_pair(__builtin_popcount(a), a) <
             make_pair(__builtin_popcount(b), b);
    });
    f.safe = D.all;
  }
  resolve(peers);
  for (auto &f : fees)
    assert(f.lower <= f.separated);
}
void proofs(const set<int> &witnesses, const vector<int> &heads) {
  set<int> used;
  for (int j : witnesses) {
    auto &t = tests[heads[j]];
    cout << "W " << j;
    print(t.id);
    print(t.word);
    cout << "\n";
    for (int i : t.id)
      used.insert(i);
  }
  for (int j : used) {
    const auto &f = fees[j];
    cout << "A " << j << " " << f.t.size() << " " << f.separated << " "
         << f.lower << " " << f.exact;
    print(f.t);
    print(f.safe);
    print(f.cert);
    cout << "\n";
  }
}
