// Necessary support conditions for unbounded CZ weights, Walsh order.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <map>
#include <set>
#include <unordered_set>
#include <vector>
using namespace std;
using K = uint64_t;
struct Pair {
  int u, v;
};
using Groups = vector<Pair>;
bool odd(int x) { return __builtin_parity(x); }
K code(const Groups &a) {
  K k = 0;
  for (auto [u, v] : a)
    k |= K(u) << (4 * v), k |= K(v) << (4 * u);
  return k;
}
struct Classes {
  vector<Groups> reps;
  vector<int> sizes;
  unordered_set<K> seen;
  bool single;
  void visit(const Groups &a) {
    if (!seen.insert(code(a)).second)
      return;
    reps.push_back(a);
    vector<Groups> q = {a};
    for (size_t j = 0; j < q.size(); ++j) {
      auto g = q[j];
      for (int n = 0; n < 16; n++) {
        int h = 1 << (n % 4), k = 1 << (n / 4);
        if (single && h == k)
          continue;
        auto f = [&](int i) { return i ^ ((k == h || i & h) ? k : 0); };
        auto w = g;
        for (auto &[x, y] : w)
          x = f(x), y = f(y);
        if (seen.insert(code(w)).second)
          q.push_back(w);
      }
    }
    sizes.push_back(q.size());
  }
  void gen(int allowed, int skip, Groups &cur) {
    if (!allowed) {
      if (!skip)
        visit(cur);
      return;
    }
    int x = __builtin_ctz(allowed);
    allowed ^= 1 << x;
    if (skip)
      gen(allowed, skip - 1, cur);
    for (int todo = allowed; todo; todo &= todo - 1) {
      int y = __builtin_ctz(todo);
      cur.push_back({x, y});
      gen(allowed ^ (1 << y), skip, cur);
      cur.pop_back();
    }
  }
  Classes(bool unit) : single(unit) {
    Groups g;
    seen.reserve(2200000);
    gen(unit ? 65534 : 65535, unit ? 3 : 0, g);
    assert(seen.size() == (unit ? 4729725 : 2027025));
  }
};
// X_2i and X_2i+1 are p_u+p_v and p_u-p_v.  Their absolute
// values must differ.  Signed equalities propagate across pairs.
struct State {
  int label[17] = {};
  int n;
  unsigned nz = 0;
  State(int pairs, bool unit, bool first) : n(2 * pairs + unit) {
    for (int i = 0; i < n; ++i)
      label[i] = i + 1;
    if (first)
      for (int i = 0; i < n; i += 2)
        label[i] = 1;
    if (first || unit)
      nz = 1u << (unit ? n : 1);
    if (first)
      nz = 2;
  }
  int val(int x) const { return x < 0 ? -label[-x - 1] : label[x - 1]; }
  bool merge(int x, int y) {
    int a = val(x), b = val(y);
    if (a == b)
      return true;
    if (!a)
      swap(a, b);
    if (a < 0)
      a = -a, b = -b;
    if (a == -b)
      b = 0;
    if ((nz >> a) & 1) {
      if (!b)
        return false;
      nz |= 1u << abs(b);
    }
    for (int i = 0; i < n; ++i)
      if (label[i] == a)
        label[i] = b;
      else if (label[i] == -a)
        label[i] = -b;
    for (int i = 0; i + 1 < n; i += 2)
      if (abs(label[i]) == abs(label[i + 1]))
        return false;
    return true;
  }
  bool pin(int x) {
    int a = abs(val(x));
    if (!a)
      return false;
    nz |= 1u << a;
    return true;
  }
};
struct Scan {
  Groups rows;
  long long signedok = 0, transposeok = 0, initial = 0;
  bool signs() {
    // On full rank 2x2 cells the complementary matrix entries have
    // signs det(block)/2. These signs must factor through the vertices.
    State components(8, false, false);
    for (int i = 0; i < 8; i++) {
      auto [x, y] = rows[i];
      for (int j = 0; j < 8; j++) {
        auto [a, b] = qs[j];
        if (odd((x ^ y) & (a ^ b))) {
          int v = j + 9;
          if (odd(x & a) != odd(y & b))
            v = -v;
          // This union is on vertices, not Walsh modes.
          int p = components.val(i + 1), q = components.val(v);
          if (p == -q)
            return false;
          for (auto &t : components.label) {
            if (t == p)
              t = q;
            else if (t == -p)
              t = -q;
          }
        }
      }
    }
    ++signedok;
    Scan back(qs, false);
    back.qs = rows;
    State other(8, false, false);
    if (!back.propagate(other))
      return false;
    ++transposeok;
    return true;
  }
  int f[16][9] = {};
  bool unit;
  int n;
  vector<Pair> qs;

  long long nodes = 0;
  vector<Groups> examples;
  Scan(const Groups &a, bool single) : unit(single), n(a.size() + unit) {
    rows = a;
    for (int y = 0; y < 16; ++y) {
      int i = 0;
      for (auto [x, v] : a) {
        f[y][i] = (1 + 2 * i + odd(y & (x ^ v))) * (odd(y & x) ? -1 : 1);
        ++i;
      }
      if (unit)
        f[y][i] = 1 + 2 * i;
    }
  }
  bool propagate(State &s) {
    for (;;) {
      auto before = s;
      for (auto [a, b] : qs) {
        int piv[2] = {};
        for (int i = 0; i < n; ++i) {
          int x = f[a][i], y = f[b][i];
          int t = s.val(x), u = s.val(y);
          if (abs(t) == abs(u)) {
            if (!s.pin(x))
              return false;
            int h = t != u;
            if (piv[h] && !s.merge(piv[h], x))
              return false;
            piv[h] = x;
          }
          for (int j = 0; j < i; ++j) {
            int v = f[a][j], w = f[b][j];
            if (s.val(x) == s.val(v) && !s.merge(y, w))
              return false;
            if (s.val(y) == s.val(w) && !s.merge(x, v))
              return false;
            if (s.val(x) == -s.val(v) && s.val(y) == -s.val(w))
              return false;
          }
        }
        if (piv[0] && piv[1] && abs(s.val(piv[0])) == abs(s.val(piv[1])))
          return false;
      }
      if (equal(s.label, s.label + s.n, before.label))
        return true;
    }
  }
  void solve(int mask, int pairs, State s) {
    ++nodes;
    if (!pairs) {
      ++initial;
      if (qs.size() == 8 && !signs())
        return;

      examples.push_back(qs);
      return;
    }
    if (__builtin_popcount(mask) < 2 * pairs)
      return;
    int x = __builtin_ctz(mask);
    mask ^= 1 << x;
    if (__builtin_popcount(mask) >= 2 * pairs)
      solve(mask, pairs, s);
    for (int t = mask; t; t &= t - 1) {
      int y = __builtin_ctz(t);
      auto trial = s;
      qs.push_back({x, y});
      if (propagate(trial))
        solve(mask ^ (1 << y), pairs - 1, trial);
      qs.pop_back();
    }
  }
};
void write(const Groups &g) {
  for (auto [x, y] : g)
    printf(" %d", 16 * x + y);
}
int main() {
  for (int unit : {0, 1}) {
    Classes c(unit);

    for (int size : {8, 6, 5}) {
      if (size == 8 && unit)
        continue;
      int j = 0;
      for (auto g : c.reps) {
        Scan z(g, unit);
        z.solve(size == 8 ? 65535 : 65534, size,
                State(g.size(), unit, size != 8));
        printf("%d %d %d %d %lld", unit, size, j, c.sizes[j], z.nodes);
        write(g);
        printf(" %lld %lld %lld", z.initial, z.signedok, z.transposeok);

        for (auto &t : z.examples)
          write(t);
        puts("");
        fflush(stdout);
        ++j;
      }
    }
  }
}
