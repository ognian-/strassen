// Exact adaptive trees for count responses on at most ten original marks.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using mask = unsigned __int128;
using word = uint64_t;
static int count(mask x) {
  return __builtin_popcountll(word(x)) + __builtin_popcountll(word(x >> 64));
}
static int bit(mask x) {
  return word(x) ? __builtin_ctzll(word(x))
                 : 64 + __builtin_ctzll(word(x >> 64));
}
struct Key {
  mask S;
  int code;
  bool operator==(const Key &k) const { return k.S == S && k.code == code; }
};
struct Hash {
  size_t operator()(const Key &k) const {
    word z = word(k.S) ^ (word(k.S >> 64) * 0xa0761d6478bd642full) ^
             (word(k.code) * 0xe7037ed1a0b428dbull);
    z ^= z >> 30;
    z *= 0xbf58476d1ce4e5b9ull;
    return z ^ (z >> 27);
  }
};
struct Question {
  int m;
  int size;
  int worst;
  vector<mask> children;
};
struct Solver {
  int n, L, k;
  vector<int> rows;
  vector<Question> questions;
  vector<vector<mask>> ends;
  unordered_map<Key, int, Hash> memo;
  uint64_t trial = 0, steps = 0;
  mask full;
  void read() {
    cin >> n >> L >> k;
    assert(0 < n && n <= 81 && L <= 10);
    full = (mask(1) << n) - 1;
    rows.resize(n);
    for (auto &x : rows)
      cin >> x;
    for (int m = 1; m < (1 << L); m++) {
      vector<mask> groups(L + 1);
      for (int i = 0; i < n; i++)
        groups[count(m & rows[i])] |= mask(1) << i;
      int worst = 0;
      vector<mask> children;
      for (mask s : groups)
        if (s) {
          worst = max(worst, count(s));
          children.push_back(s);
        }
      if (worst < n)
        questions.push_back({m, count(m), worst, children});
    }
    sort(questions.begin(), questions.end(),
         [](const Question &a, const Question &b) {
           return tie(a.worst, a.size, a.m) < tie(b.worst, b.size, b.m);
         });
  }
  bool done(mask S) const {
    if ((S & (S - 1)) == 0)
      return true;
    for (mask z : ends[bit(S)])
      if (!(S & ~z))
        return true;
    return false;
  }
  int solve(mask S, int used, int d, int r) {
    if (done(S))
      return 0;
    if (d == 0)
      return -1;
    if (r >= d - 1 && r > 0 && used == 0)
      r = d - 1;
    if (r >= d)
      used = 0, r = d - 1;
    int live = 0;
    int x = rows[bit(S)];
    for (mask u = S; u; u &= u - 1)
      live |= x ^ rows[bit(u)];
    used &= live;
    Key key{S, (d << 16) | (r << 12) | used};
    auto known = memo.find(key);
    if (known != memo.end())
      return known->second;
    steps++;
    if (!r && used) {
      // A repeated current cannot resolve two hidden sets that now agree
      // on every fresh bit. Check the whole fibre, not just its pairs.
      mask parts[1024] = {};
      bool failed = false;
      for (mask u = S; u; u &= u - 1) {
        int j = bit(u);
        mask &v = parts[rows[j] & ~used];
        v |= mask(1) << j;
        if (!done(v)) {
          failed = true;
          break;
        }
      }
      if (failed)
        return memo.emplace(key, -1).first->second;
    }
    for (const auto &q : questions) {
      if ((q.m & ~live) || (!r && (q.m & used)))
        continue;
      int reset = !!(q.m & used);
      bool fit = true;
      array<mask, 11> split;
      int t = 0;
      trial++;
      for (mask group : q.children) {
        mask U = group & S;
        if (!U)
          continue;
        if (U == S) {
          fit = false;
          break;
        }
        if (!done(U)) {
          if (d == 1) {
            fit = false;
            break;
          }
          split[t++] = U;
        }
      }
      if (!fit)
        continue;
      if (t > 1) {
        int w = 0;
        for (int i = 1; i < t; i++)
          if (count(split[i]) > count(split[w]))
            w = i;
        swap(split[0], split[w]);
      }
      for (int i = 0; i < t; i++) {
        if (solve(split[i], reset ? q.m : used | q.m, d - 1, r - reset) < 0) {
          fit = false;
          break;
        }
      }
      if (fit)
        return memo.emplace(key, q.m).first->second;
    }
    return memo.emplace(key, -1).first->second;
  }
  void trace(mask S, int used, int d, int r, vector<int> &tree) {
    int m = solve(S, used, d, r);
    assert(m >= 0);
    tree.push_back(m);
    if (!m)
      return;
    const auto &q = *find_if(questions.begin(), questions.end(),
                             [m](const auto &u) { return u.m == m; });
    int reset = !!(used & m);
    for (mask U : q.children)
      if (U & S)
        trace(U & S, reset ? m : used | m, d - 1, r - reset, tree);
  }
  void task() {
    memo.clear();
    ends.assign(n, {});
    int t;
    cin >> t;
    for (int h = 0; h < t; h++) {
      word lo, hi;
      cin >> lo >> hi;
      mask M = lo | (mask(hi) << 64);
      for (mask q = M; q; q &= q - 1)
        ends[bit(q)].push_back(M);
    }
    for (int r : {0, 1, L}) {
      int d = 0;
      while (solve(full, 0, d, r) < 0) {
        d++;
        assert(d <= L);
      }
      vector<int> v;
      trace(full, 0, d, r, v);
      cout << d << ' ' << v.size();
      for (int m : v)
        cout << ' ' << m;
      cout << ' ';
    }
    cout << '\n';
  }
};
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int cases;
  cin >> cases;
  for (int h = 0; h < cases; h++) {
    Solver s;
    s.read();
    for (int j = 0; j < s.k; j++)
      s.task();
    cout << s.trial << ' ' << s.steps << '\n';
    cout.flush();
  }
}
