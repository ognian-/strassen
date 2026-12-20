// Restoration after an erased or wrong physical answer.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
using m = uint64_t;
constexpr int K = 11;
constexpr m ALL = (m(1) << 44) - 1;
constexpr int INF = 10000;
struct Fee {
  int c = INF;
  int ask = -1;
};
struct Point {
  m support, clean;
  bool operator==(const Point &) const = default;
};
struct Hash {
  size_t operator()(Point const &a) const {
    m x = a.support * 0x9e3779b97f4a7c15ull ^ a.clean * 0xbf58476d1ce4e5b9ull;
    return x ^ (x >> 31);
  }
};
struct Solver {
  array<m, K> probes;
  array<int, 44> ids{}, values{};
  array<int, K> cost;
  vector<m> goals;
  unordered_map<m, Fee> normal, erasure;
  unordered_map<Point, Fee, Hash> wrong;
  unordered_map<Point, int, Hash> blocked;
  int fee(m s) {
    int c = 1 + popcount(s);
    for (int j = 0; j < 6; j++)
      if (s & probes[j])
        c += 3;
    return c;
  }
  int price(m s, m a) { return min(fee(a), fee(s ^ a)); }
  bool done(m s) {
    for (auto z : goals)
      if (!(s & ~z))
        return true;
    return false;
  }
  void input() {
    for (int j = 0; j < K; j++) {
      cin >> probes[j];
      for (int i = 0; i < 44; i++)
        ids[i] |= ((probes[j] >> i) & 1) << j;
    }
    for (auto &v : values)
      cin >> v;
    for (int j = 0; j < 9; j++) {
      m goal = 0;
      for (int i = 0; i < 44; i++)
        if (values[i] >> j & 1)
          goal |= m(1) << i;
      if (goal)
        goals.push_back(goal);
    }
    sort(goals.begin(), goals.end(),
         [](m a, m b) { return popcount(a) > popcount(b); });
    for (int j = 0; j < K; j++)
      cost[j] = price(ALL, probes[j]);
  }
  Fee simple(m s, bool erased) {
    if (done(s))
      return {0, 0};
    auto &T = erased ? erasure : normal;
    auto it = T.find(s);
    if (it != T.end())
      return it->second;
    Fee out;
    int bare = erased ? simple(s, false).c : 0;
    for (int j = 0; j < K; j++) {
      m a = s & probes[j], b = s ^ a;
      if (!a || !b)
        continue;
      int p = price(s, a);
      if (p + bare >= out.c)
        continue;
      if (popcount(a) < popcount(b))
        swap(a, b);
      int f = simple(a, erased).c;
      if (p + f >= out.c)
        continue;
      int g = simple(b, erased).c;
      int score = p + max({f, g, bare});
      if (score < out.c)
        out = {score, j + 1};
    }
    assert(out.c < INF);
    return T.emplace(s, out).first->second;
  }
  Fee faulty(m s, m c, int cap = INF) {
    if (done(s))
      return {0, 0};
    if (!c)
      return simple(s, false);
    Point key{s, c};
    auto it = wrong.find(key);
    if (it != wrong.end())
      return it->second;
    auto failure = blocked.find(key);
    if (failure != blocked.end() && failure->second >= cap)
      return {};
    int lb = simple(s, false).c;
    if (lb > cap)
      return {};
    Fee out;
    array<pair<int, int>, K> order;
    int n = 0;
    for (int j = 0; j < K; j++) {
      m a = s & probes[j];
      if (!a || a == s)
        continue;
      int p = price(s, a);
      int f = max(simple(c | a, false).c, simple(c | (s ^ a), false).c);
      if (p + f <= cap)
        order[n++] = {p + f, j};
    }
    sort(order.begin(), order.begin() + n);
    for (int t = 0; t < n; t++) {
      auto [guess, j] = order[t];
      if (guess >= out.c)
        break;
      m a = s & probes[j], b = s ^ a;
      int p = price(s, a), limit = min(cap, out.c - 1) - p;
      if (popcount(a & c) < popcount(b & c))
        swap(a, b);
      int f = faulty(c | a, c & a, limit).c;
      if (f > limit)
        continue;
      int g = faulty(c | b, c & b, limit).c;
      if (g > limit)
        continue;
      int score = p + max(f, g);
      if (score < out.c)
        out = {score, j + 1};
    }
    if (out.ask > 0)
      wrong.emplace(key, out);
    else
      blocked[key] = cap;
    return out;
  }
  void trace(m s, m c, int mode, vector<int> &word) {
    auto v = mode == 2 ? faulty(s, c) : simple(s, mode == 1);
    word.push_back(v.ask);
    if (!v.ask)
      return;
    m a = s & probes[v.ask - 1], b = s ^ a;
    if (mode == 2) {
      trace(c | a, c & a, mode, word);
      trace(c | b, c & b, mode, word);
    } else {
      trace(a, 0, mode, word);
      trace(b, 0, mode, word);
      if (mode == 1)
        trace(s, 0, 0, word);
    }
  }
  using Clause = array<unsigned, 3>;
  vector<Clause> clauses;
  unordered_set<unsigned> tried;
  int result = INF;
  unsigned chosen = 0;
  void conflicts() {
    for (int i = 0; i < 44; i++)
      for (int j = i + 1; j < 44; j++) {
        unsigned a = ids[i] ^ ids[j];
        int z = values[i] & values[j];
        if (!z)
          clauses.push_back({a, 0, 0});
        else
          for (int k = j + 1; k < 44; k++)
            if (!(values[k] & z) && (values[i] & values[k]) &&
                (values[j] & values[k])) {
              unsigned b = ids[i] ^ ids[k];
              Clause t{a, b, a ^ b};
              sort(t.begin(), t.end());
              clauses.push_back(t);
            }
      }
    auto width = [](Clause c) { return popcount(c[0] | c[1] | c[2]); };
    sort(clauses.begin(), clauses.end(), [&](Clause a, Clause b) {
      return make_pair(width(a), a) < make_pair(width(b), b);
    });
    clauses.erase(unique(clauses.begin(), clauses.end()), clauses.end());
  }
  void search(int h, int p, unsigned lo, unsigned hi, int step) {
    if (p >= result || !tried.insert(lo | (hi << K)).second)
      return;
    while (step < int(clauses.size())) {
      auto t = clauses[step];
      bool good = false;
      for (unsigned a : t)
        if (popcount(a & lo) + 2 * popcount(a & hi) >= h) {
          good = true;
          break;
        }
      if (!good)
        break;
      step++;
    }
    if (step == int(clauses.size())) {
      chosen = lo | (hi << K);
      result = p;
      return;
    }
    auto t = clauses[step];
    for (unsigned q = t[0] | t[1] | t[2]; q; q &= q - 1) {
      int k = countr_zero(q);
      unsigned b = 1u << k;
      if (p + cost[k] >= result)
        continue;
      assert(!(lo & hi & b));
      search(h, p + cost[k], lo ^ b, hi | (lo & b), step);
    }
  }
  void solve(bool adaptive) {
    conflicts();
    for (int h = 1; h <= 3; h++) {
      tried.clear();
      result = INF;
      chosen = 0;
      search(h, 0, 0, 0, 0);
      cout << result << " " << chosen << " " << tried.size() << " ";
    }
    for (int mode = 0; mode < 2 + int(adaptive); mode++) {
      vector<int> word;
      trace(ALL, ALL, mode, word);
      int f = mode == 2 ? faulty(ALL, ALL).c : simple(ALL, mode == 1).c;
      cout << f << " " << word.size() << " ";
      for (int x : word)
        cout << x << " ";
    }
    cout << normal.size() << " " << erasure.size() << " " << wrong.size()
         << "\n"
         << flush;
  }
};
int main() {
  int n, a;
  cin >> n >> a;
  for (int i = 0; i < n; i++) {
    Solver s;
    s.input();
    s.solve(a);
  }
}
