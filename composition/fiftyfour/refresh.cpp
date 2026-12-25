// Paid fresh group reads. The posted, possibly stale, table has
// already restricted this set of raw promises. The adversary can spend
// a single further lie on any unverified query, including repeated ones.
#include "questions.hpp"
struct Memo {
  int lo = 1, hi = 1000000, j = -1;
};
template <int C> struct Game {
  using B = Bits<C>;
  struct State {
    B x, u;
    bool operator==(const State &) const = default;
  };
  struct Hash {
    size_t operator()(const State &s) const {
      uint64_t h = 1;
      for (auto v : s.x.a)
        h = (h ^ (v + (h >> 30))) * 0x9e3779b97f4a7c15ull;
      for (auto v : s.u.a)
        h = (h ^ (v + (h >> 30))) * 0x9e3779b97f4a7c15ull;
      return h ^ (h >> 27);
    }
  };
  unordered_map<State, Memo, Hash> memo;
  B yes[16], action[3], all;
  int raw, group;
  bool secure;
  long long calls = 0;
  vector<array<int, 3>> tree;
  int fee(int j) const { return j < 12 ? raw : group; }
  int terminal(B x) const {
    for (int k = 0; k < 3; k++)
      if (!(x - action[k]).any())
        return k;
    return -1;
  }
  State child(State s, int j, bool bit) const {
    B y = bit ? s.x & yes[j] : s.x - yes[j];
    return {(j < 12 || !secure) ? y | s.u : y, y & s.u};
  }
  bool ok(State s, int t) {
    ++calls;
    if (terminal(s.x) >= 0)
      return true;
    if (t < min(raw, group))
      return false;
    auto it = memo.find(s);
    if (it != memo.end()) {
      if (it->second.lo > t)
        return false;
      if (it->second.hi <= t)
        return true;
    }
    array<array<int, 3>, 16> tests;
    int n = 0;
    for (int j = 0; j < 16; j++) {
      if (fee(j) > t)
        continue;
      if (!(s.x & yes[j]).any() || !(s.x - yes[j]).any())
        continue;
      auto size = [&](State v) { return v.x.size() + 3 * v.u.size(); };
      int a = size(child(s, j, 0)), b = size(child(s, j, 1));
      tests[n++] = {max(a, b), j, int(b > a)};
    }
    sort(tests.begin(), tests.begin() + n);
    for (int i = 0; i < n; i++) {
      auto [_, j, f] = tests[i];
      if (ok(child(s, j, f), t - fee(j)) && ok(child(s, j, !f), t - fee(j))) {
        auto &e = memo[s];
        e.hi = t;
        e.j = j;
        return true;
      }
    }
    memo[s].lo = t + 1;
    return false;
  }
  int emit(State s, int t) {
    int a = terminal(s.x), j = -1, b = 0;
    if (a == -1) {
      auto m = memo.at(s);
      j = m.j;
      assert(j >= 0 && t >= m.hi);
      a = emit(child(s, j, 0), t - fee(j));
      b = emit(child(s, j, 1), t - fee(j));
    }
    tree.push_back({j, a, b});
    return tree.size() - 1;
  }
  void solve(int n, int g, int r, int safe, int lies, int bound) {
    raw = r;
    group = g;
    secure = safe;
    assert(n > 0 && n <= C * 64 && r > 0 && g > 0);
    for (int i = 0; i < n; i++) {
      int w, m;
      cin >> w >> m;
      all.set(i);
      for (int j = 0; j < 16; j++)
        if (w >> j & 1)
          yes[j].set(i);
      for (int j = 0; j < 3; j++)
        if (m >> j & 1)
          action[j].set(i);
    }
    State s = {all, lies ? all : B{}};
    // A negative bound requests just a feasible tree at the supplied budget.
    int lo = -1, hi = bound < 0 ? -bound : bound * r;
    assert(ok(s, hi));
    while (bound > 0 && lo + 1 < hi) {
      int t = (lo + hi) / 2;
      if (ok(s, t))
        hi = t;
      else
        lo = t;
    }
    emit(s, hi);
    cout << hi << " " << memo.size() << " " << calls << " " << tree.size()
         << "\n";
    for (auto [j, x, y] : tree)
      cout << j << " " << x << " " << y << "\n";
  }
};
int main() {
  int n, g, r, s, l, b;
  while (cin >> n >> g >> r >> s >> l >> b) {
    if (n <= 128)
      Game<2>().solve(n, g, r, s, l, b);
    else if (n <= 192)
      Game<3>().solve(n, g, r, s, l, b);
    else
      Game<6>().solve(n, g, r, s, l, b);
  }
}
