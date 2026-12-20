// Two hidden digit classes, at most 81 signed candidates each.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using u = uint64_t;
struct Set {
  u a = 0, b = 0, c = 0;
  bool operator==(const Set &) const = default;
  int count() const { return popcount(a) + popcount(b) + popcount(c); }
  explicit operator bool() const { return a || b || c; }
  int first() const {
    return a ? countr_zero(a) : b ? 64 + countr_zero(b) : 128 + countr_zero(c);
  }
  void add(int i) {
    if (i < 64)
      a |= u(1) << i;
    else if (i < 128)
      b |= u(1) << (i - 64);
    else
      c |= u(1) << (i - 128);
  }
  void pop() {
    if (a)
      a &= a - 1;
    else if (b)
      b &= b - 1;
    else
      c &= c - 1;
  }
  Set operator&(Set y) const { return {a & y.a, b & y.b, c & y.c}; }
  bool in(Set y) const { return !(a & ~y.a) && !(b & ~y.b) && !(c & ~y.c); }
};
struct Query {
  int mask, n, worst;
  vector<Set> groups;
};
struct Key {
  Set states;
  int code;
  bool operator==(const Key &) const = default;
};
struct Hash {
  size_t operator()(const Key &k) const {
    auto [a, b, c] = k.states;
    u x = (a * 0x9e3779b97f4a7c15ull) ^ (b * 0x94d049bb133111ebull) ^
          (c * 0xbf58476d1ce4e5b9ull) ^ k.code;
    return (x ^ (x >> 31)) * 0xbf58476d1ce4e5b9ull;
  }
};
struct Solver {
  vector<int> obs;
  Set init, low, high;
  vector<vector<Set>> leaves;
  unordered_map<Key, int, Hash> memo;
  int L, digit;
  vector<Query> queries;
  long long trials = 0;
  vector<int> inv;
  void read() {
    int n, k;
    cin >> n >> L >> k;
    digit = 1 << (L - 1);
    assert(n <= 162 && L <= 11);
    obs.resize(n);
    leaves.resize(n);
    for (int i = 0; i < n; ++i) {
      cin >> obs[i];
      init.add(i);
      if (obs[i] & digit)
        high.add(i);
      else
        low.add(i);
    }
    for (int j = 0; j < k; j++) {
      Set z;
      cin >> z.a >> z.b >> z.c;
      for (Set t = z; t; t.pop())
        leaves[t.first()].push_back(z);
    }
    for (int m = 1; m < (1 << L); m++) {
      array<Set, 12> groups{};
      for (int i = 0; i < n; i++)
        groups[popcount(unsigned(m & obs[i]))].add(i);
      Query q{m, popcount(unsigned(m)), 0, {}};
      for (auto s : groups)
        if (s) {
          q.groups.push_back(s);
          q.worst = max(q.worst, s.count());
        }
      if (q.groups.size() > 1)
        queries.push_back(move(q));
    }
    sort(queries.begin(), queries.end(), [](auto &a, auto &b) {
      return tie(a.n, a.worst, a.mask) < tie(b.n, b.worst, b.mask);
    });
    inv = vector<int>(1 << L, -1);
    for (int i = 0; i < queries.size(); i++)
      inv[queries[i].mask] = i;
  }
  bool done(Set s) const {
    for (auto z : leaves[s.first()])
      if (s.in(z))
        return true;
    return false;
  }

  struct Layer {
    int fee = 1000, ask = -1;
  };
  unordered_map<Key, Layer, Hash> bill;
  // Every pooled count can be replaced by singleton tests at the same
  // attachment fee. The unrestricted-depth optimum uses only singletons.
  Layer solo(Set s, int forbidden) {
    if (done(s))
      return {0, 0};
    Key key{s, -forbidden - 1};
    auto it = bill.find(key);
    if (it != bill.end())
      return it->second;
    Layer best;
    for (int a = 0; a < L; a++) {
      if (forbidden >> a & 1)
        continue;
      int ix = inv[1 << a];
      if (ix < 0)
        continue;
      auto &q = queries[ix];
      Set A = s & q.groups[0], B = s & q.groups[1];
      if (!A || !B)
        continue;
      int c = 1 + solo(A, forbidden).fee;
      if (c >= best.fee)
        continue;
      c = max(c, 1 + solo(B, forbidden).fee);
      if (c < best.fee)
        best = {c, q.mask};
    }
    return bill.emplace(key, best).first->second;
  }
  // Relax the final question by conflict pairs before the complete
  // intersection check. A zero entry denotes a common feasible leaf.
  struct Tests {
    array<u, 16> x{};
  };
  struct Pair {
    int y;
    Tests available;
  };
  vector<vector<Pair>> conflicts;
  vector<Tests> free;
  void clash() {
    int n = obs.size();
    conflicts.resize(n);
    for (int i = 0; i < n; i++)
      for (int j = i + 1; j < n; j++) {
        Set r;
        r.add(i);
        r.add(j);
        if (done(r))
          continue;
        Pair z;
        z.y = j;
        for (unsigned k = 0; k < queries.size(); k++) {
          unsigned m = queries[k].mask;
          if (popcount(m & obs[i]) != popcount(m & obs[j]))
            z.available.x[k / 64] |= u(1) << (k % 64);
        }
        conflicts[i].push_back(z);
      }
    free.resize(1 << L);
    for (int i = 0; i < (1 << L); i++)
      for (unsigned k = 0; k < queries.size(); k++)
        if (!(i & queries[k].mask))
          free[i].x[k / 64] |= u(1) << (k % 64);
  }
  Layer single(Set s, int forbidden) {
    Tests allowed = free[forbidden];
    for (Set t = s; t; t.pop()) {
      int i = t.first();
      for (auto &b : conflicts[i]) {
        Set r;
        r.add(b.y);
        if (!r.in(s))
          continue;
        u any = 0;
        for (int j = 0; j < 16; j++)
          any |= allowed.x[j] &= b.available.x[j];
        if (!any)
          return {};
      }
    }
    for (int j = 0; j < 16; j++)
      for (u m = allowed.x[j]; m; m &= m - 1) {
        auto &q = queries[64 * j + countr_zero(m)];
        bool possible = true;
        for (Set a : q.groups) {
          auto h = a & s;
          if (h && !done(h)) {
            possible = false;
            break;
          }
        }
        if (possible)
          return {q.n, q.mask};
      }
    return {};
  }
  Layer solve(Set s, int used, int d, int r, int cap = 999) {
    if (done(s))
      return {0, 0};
    if (!d || !cap)
      return {};
    if (r >= d)
      used = 0, r = d - 1;
    int p = obs[s.first()], live = 0;
    for (Set h = s; h; h.pop())
      live |= p ^ obs[h.first()];
    used &= live;
    int blocked = r ? 0 : used;
    if (d == 1) {
      auto z = single(s, blocked);
      return z;
    }
    Key key{s, (d << 16) | (r << 12) | used};
    auto it = bill.find(key);
    if (it != bill.end())
      return it->second;
    // A complete set of singleton answers on available labels suffices.
    if (d >= popcount(unsigned(live & ~blocked)))
      return solo(s, blocked);
    Layer best;
    int stop = -1;
    if (cap >= d) {
      auto lower = solo(s, blocked);
      if (lower.fee <= d || lower.fee >= 1000)
        return lower;
      stop = lower.fee;
      if (stop > cap)
        return {};
    }
    auto zz = memo.find(key);
    if (zz != memo.end() && zz->second >= cap)
      return {};
    // A query already costing cap needs every child to terminate.
    for (auto &q : queries) {
      if (q.n >= best.fee || q.n > cap)
        break;
      if (q.mask & (~live | blocked))
        continue;
      if (d < cap && q.n > 1 && best.fee <= d)
        break;
      int count = 0;
      array<Set, 12> children;
      bool ok = true;
      trials++;
      for (auto b : q.groups) {
        auto h = s & b;
        if (!h)
          continue;
        if (h == s) {
          ok = false;
          break;
        }
        if (!done(h))
          children[count++] = h;
      }
      if (!ok)
        continue;
      int next = min(best.fee - 1, cap) - q.n;
      if (count && next <= 0)
        continue;
      int maxpos = 0;
      for (int i = 1; i < count; i++)
        if (children[i].count() > children[maxpos].count())
          maxpos = i;
      if (count > 1)
        swap(children[0], children[maxpos]);
      int cost = q.n;
      bool reset = used & q.mask;
      for (int t = 0; t < count; t++) {
        auto z = solve(children[t], reset ? q.mask : used | q.mask, d - 1,
                       r - reset, next);
        if (z.fee > next) {
          ok = false;
          break;
        }
        cost = max(cost, z.fee + q.n);
      }
      if (ok) {
        best = {cost, q.mask};
        if (cost == stop)
          break;
      }
    }
    if (best.ask >= 0 || cap == 999)
      return bill.emplace(key, best).first->second;
    memo[key] = max(memo[key], cap);
    return {};
  }
  void trace(Set s, int used, int d, int r, vector<int> &word, int cap) {
    auto z = solve(s, used, d, r, cap);
    assert(z.ask >= 0 && z.fee <= cap);
    word.push_back(z.ask);
    if (!z.ask)
      return;
    auto &q = queries[inv[z.ask]];
    bool reset = used & q.mask;
    assert(r >= reset);
    for (auto b : q.groups)
      if (auto h = s & b)
        trace(h, reset ? q.mask : used | q.mask, d - 1, r - reset, word,
              z.fee - q.n);
  }
  void run() {
    assert(L <= 10);
    clash();
    int floor = solo(init, 0).fee;
    int prev = 1000;
    cout << floor << " ";
    for (int d = 1; d <= floor; d++) {
      auto z = solve(init, 0, d, 2);
      assert(z.fee >= floor && z.fee <= prev);
      prev = z.fee;
      vector<int> w;
      if (z.fee < 1000)
        trace(init, 0, d, 2, w, z.fee);
      cout << z.fee << " " << w.size() << " ";
      for (int a : w)
        cout << a << " ";
      if (z.fee == floor)
        break;
    }
    cout << trials << " " << bill.size() << " " << memo.size() << "\n" << flush;
  }
};
int main() {
  int n;
  cin >> n;
  for (int j = 0; j < n; j++) {
    Solver q;
    q.read();
    q.run();
  }
}
