// Public questions, one transcript for both purchase limits. State x is
// the whole belief and u its subset still permitting one false reply.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;

template <int C> struct Bits {
  uint64_t a[C]{};
  bool any() const {
    uint64_t t = 0;
    for (auto u : a)
      t |= u;
    return t;
  }
  void set(int j) { a[j >> 6] |= uint64_t(1) << (j & 63); }
  int first() const {
    for (int j = 0; j < C; j++)
      if (a[j])
        return 64 * j + countr_zero(a[j]);
    return -1;
  }
  int size() const {
    int s = 0;
    for (auto t : a)
      s += popcount(t);
    return s;
  }
  bool operator==(const Bits &) const = default;
  Bits operator&(Bits v) const {
    for (int j = 0; j < C; j++)
      v.a[j] &= a[j];
    return v;
  }
  Bits operator-(Bits v) const {
    for (int j = 0; j < C; j++)
      v.a[j] = a[j] & ~v.a[j];
    return v;
  }
  Bits operator|(Bits v) const {
    for (int j = 0; j < C; j++)
      v.a[j] |= a[j];
    return v;
  }
};
struct Code {
  int8_t low = 1, high = 40;
  int8_t k = -1;
};
template <int C> struct Game {
  using B = Bits<C>;
  struct State {
    B x, u;
    unsigned used;
    bool operator==(const State &) const = default;
  };
  struct Hash {
    size_t operator()(const State &v) const {
      uint64_t h = v.used;
      for (auto a : v.x.a)
        h = (h ^ (a + (h >> 30))) * 0x9e3779b97f4a7c15ull;
      for (auto a : v.u.a)
        h = (h ^ (a + (h >> 30))) * 0x9e3779b97f4a7c15ull;
      return h ^ (h >> 27);
    }
  };
  struct Step {
    int cost, k;
    State a, b;
  };
  B E[32], G[63], sing[63], all;
  uint64_t answer[64 * C];
  int n, l, questions;
  bool once;
  unordered_map<State, Code, Hash> M;
  long long calls = 0;
  vector<array<int, 3>> tree;

  Game(int n_, int l_, int h) : n(n_), l(l_), questions(h) {
    assert(n >= 1 && n <= 64 * C && l > 0 && l < 64 && questions > 0 &&
           questions <= 32);
    for (int i = 0; i < n; i++) {
      unsigned e;
      cin >> e >> answer[i];
      all.set(i);
      assert(answer[i] && answer[i] >> l == 0);
      for (int j = 0; j < questions; j++)
        if ((e >> j) & 1)
          E[j].set(i);
      for (int j = 0; j < l; j++)
        if ((answer[i] >> j) & 1) {
          G[j].set(i);
          if (popcount(answer[i]) == 1)
            sing[j].set(i);
        }
    }
  }
  int terminal(B x) const {
    for (uint64_t a = answer[x.first()]; a; a &= a - 1)
      if (!(x - G[countr_zero(a)]).any())
        return countr_zero(a);
    return -1;
  }
  unsigned next(unsigned prev, int j) const {
    return once ? prev | (1u << j) : 0u;
  }

  bool ok(State s, int t) {
    calls++;
    auto [x, u, used] = s;
    if (terminal(x) >= 0)
      return true;
    if (!t)
      return false;
    auto it = M.find(s);
    if (it != M.end()) {
      if (it->second.low > t)
        return false;
      if (it->second.high <= t)
        return true;
    }
    // Outputs forced by some individual input require disjoint leaves.
    // An input still entitled to its first lie has t+1 transcripts after
    // padding.
    int m = 0, lim = 1 << t;
    if (l * (t + 1) > lim) {
      for (int j = 0; j < l; j++) {
        if ((u & sing[j]).any())
          m += t + 1;
        else if ((x & sing[j]).any())
          m++;
      }
      if (m > lim)
        return false;
    }
    Step L[32];
    int r = 0;
    for (int j = 0; j < questions; j++) {
      if (used & (1u << j))
        continue;
      B y = x & E[j], z = x - E[j];
      if (!y.any() || !z.any())
        continue;
      int a = (u & E[j]).size(), b = (u - E[j]).size();
      int p = y.size() + a * (t - 1) + b, q = z.size() + b * (t - 1) + a;
      if (q > p)
        swap(y, z), swap(p, q);
      auto h = next(used, j);
      L[r++] = {p, j, {y | u, y & u, h}, {z | u, z & u, h}};
    }
    sort(L, L + r, [](auto &a, auto &b) {
      return a.cost < b.cost || (a.cost == b.cost && a.k < b.k);
    });
    for (int i = 0; i < r; i++) {
      auto &a = L[i];
      if (ok(a.a, t - 1) && ok(a.b, t - 1)) {
        auto &v = M[s];
        v.high = t;
        v.k = a.k;
        return true;
      }
    }
    M[s].low = t + 1;
    return false;
  }
  int emit(State s, int t) {
    int id = tree.size();
    tree.push_back({});
    int a = terminal(s.x);
    if (a >= 0)
      tree[id] = {-1, a, 0};
    else {
      auto c = M.at(s);
      assert(c.high <= t && t > 0 && c.k >= 0);
      int j = c.k;
      unsigned h = next(s.used, j);
      int f = emit({(s.x - E[j]) | s.u, s.u - E[j], h}, t - 1);
      int g = emit({(s.x & E[j]) | s.u, s.u & E[j], h}, t - 1);
      tree[id] = {j, f, g};
    }
    return id;
  }
  void solve(int lies, int start, int stop, int forbid) {
    once = forbid;
    State s = {all, lies ? all : B{}, 0};
    for (int t = start; t <= stop; t++) {
      int a = ok(s, t);
      cout << t << " " << a << " " << M.size() << " " << calls << "\n";
      if (a) {
        emit(s, t);
        for (auto [j, x, y] : tree)
          cout << j << " " << x << " " << y << "\n";
        return;
      }
    }
  }
};

int main() {
  int n, l, h, lies, start, stop, once;
  cin >> n >> l >> h >> lies >> start >> stop >> once;
  assert(stop <= 29);
  if (n <= 64)
    Game<1>(n, l, h).solve(lies, start, stop, once);
  else if (n <= 256)
    Game<4>(n, l, h).solve(lies, start, stop, once);
  else
    Game<5>(n, l, h).solve(lies, start, stop, once);
}
