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
      return tie(a.worst, a.n, a.mask) < tie(b.worst, b.n, b.mask);
    });
  }
  bool done(Set s) const {
    for (auto z : leaves[s.first()])
      if (s.in(z))
        return true;
    return false;
  }
  int solve(Set s, int used, int d, int r, int forbid) {
    if (done(s))
      return 0;
    if (!d)
      return -1;
    if (r >= d)
      used = 0, r = d - 1;
    int x = obs[s.first()], live = 0;
    for (Set z = s; z; z.pop())
      live |= x ^ obs[z.first()];
    used &= live;
    if (!(live & digit))
      forbid = 0;
    if (!r && forbid == 1)
      forbid = 0;
    if (!used && r > d - 1)
      r = d - 1;
    Key key{s, (d << 16) | (r << 13) | (forbid << 11) | used};
    auto it = memo.find(key);
    if (it != memo.end())
      return it->second;
    int obligatory = (!r ? used : 0) | (forbid == 2 ? digit : 0);
    if ((live & digit) && d >= 2) {
      // Giving away the hidden bit is a relaxation on each child.
      // An informative count must still meet the remaining deadline
      // on both projections.
      if (solve(s & low, used, d, r, 0) < 0 ||
          solve(s & high, used, d, r, 0) < 0)
        return memo.emplace(key, -1).first->second;
    }
    if (obligatory) {
      // Distinct recipe labels uniquely identify each state before deletion.
      // A whole fibre equal on the still observable bits must be legal.
      array<int, 2048> location;
      array<u, 32> active{};
      array<Set, 162> buckets;
      int k = 0;
      for (Set z = s; z; z.pop()) {
        int i = z.first(), j = obs[i] & ~obligatory;
        u bit = u(1) << (j % 64);
        if (!(active[j / 64] & bit)) {
          active[j / 64] |= bit;
          location[j] = k;
          buckets[k++].add(i);
        } else {
          auto &b = buckets[location[j]];
          b.add(i);
          if (!done(b))
            return memo.emplace(key, -1).first->second;
        }
      }
    }
    for (auto &q : queries) {
      if (q.mask & (~live | obligatory))
        continue;
      bool reset = q.mask & used;
      trials++;
      int n = 0;
      array<Set, 12> children;
      bool ok = true;
      for (Set block : q.groups) {
        auto t = s & block;
        if (!t)
          continue;
        if (t == s) {
          ok = false;
          break;
        }
        if (!done(t)) {
          if (d == 1) {
            ok = false;
            break;
          }
          children[n++] = t;
        }
      }
      if (!ok)
        continue;
      if (n > 1) {
        int maxpos = 0;
        for (int j = 1; j < n; j++)
          if (children[j].count() > children[maxpos].count())
            maxpos = j;
        swap(children[0], children[maxpos]);
      }
      int next = forbid == 1 && (q.mask & digit) ? 2 : forbid;
      for (int j = 0; j < n; j++)
        if (solve(children[j], reset ? q.mask : used | q.mask, d - 1, r - reset,
                  next) < 0) {
          ok = false;
          break;
        }
      if (ok)
        return memo.emplace(key, q.mask).first->second;
    }
    return memo.emplace(key, -1).first->second;
  }
  void trace(Set s, int used, int d, int r, int forbid, vector<int> &word) {
    int m = solve(s, used, d, r, forbid);
    assert(m >= 0);
    word.push_back(m);
    if (!m)
      return;
    auto &q = *find_if(queries.begin(), queries.end(),
                       [m](auto &x) { return x.mask == m; });
    bool f = m & used;
    int next = forbid == 1 && (m & digit) ? 2 : forbid;
    for (auto block : q.groups) {
      Set t = s & block;
      if (t)
        trace(t, f ? m : used | m, d - 1, r - f, next, word);
    }
  }
  void run() {
    for (int r = 0; r <= 2; r++) {
      int d = 0;
      while (solve(low, 0, d, r, 0) < 0 || solve(high, 0, d, r, 0) < 0) {
        d++;
        assert(d < L);
      }
      vector<int> control{digit};
      trace(low, 0, d, r, 0, control);
      trace(high, 0, d, r, 0, control);
      auto display = [](int depth, vector<int> &word) {
        cout << depth << " " << word.size() << " ";
        for (int b : word)
          cout << b << " ";
      };
      display(d + 1, control);
      bool blocked = false;
      for (int f : {0, 1}) {
        if (blocked || solve(init, 0, d, r, f) < 0) {
          blocked = true;
          display(d + 1, control);
        } else {
          vector<int> word;
          trace(init, 0, d, r, f, word);
          display(d, word);
        }
      }
    }
    cout << trials << " " << memo.size() << "\n" << flush;
  }
};
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int jobs;
  cin >> jobs;
  for (int i = 0; i < jobs; i++) {
    Solver s;
    s.read();
    s.run();
  }
}
