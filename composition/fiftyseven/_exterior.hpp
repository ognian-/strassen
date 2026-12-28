// Word 538. Catalogue the exact paid instructions, including all single
// additions to the old alphabet. State, guards and arithmetic are inherited.
#pragma once
#include "../fiftythree/loans.hpp"
#include <cassert>
#include <deque>
#include <set>
#include <unordered_map>
#include <unordered_set>
namespace exterior {
using namespace loans;
constexpr int MAXT = 1 << 22;
constexpr int N = 630;
constexpr int OLD = 310;
constexpr int INF = 100000000;
inline unsigned char old[MAXT], fixedterm[MAXT];
inline int labelcount;
struct Hash {
  size_t operator()(const State &s) const {
    size_t r = s.k * 64 + s.n;
    for (int j = 0; j < s.n + s.m; ++j)
      r = (r ^ (s.v[j] + 1)) * 0x9e3779b97f4a7c15ull;
    return r ^ (r >> 37);
  }
};
struct Same {
  bool operator()(const State &a, const State &b) const {
    return a.k == b.k && a.n == b.n && a.m == b.m &&
           equal(a.v, a.v + a.n + a.m, b.v);
  }
};
struct Tag {
  int a, b, u;
};
inline Tag normalize(Move m) {
  auto x = m.n == 2 ? m.a : m.b;
  auto y = m.n == 2 ? m.b : m.c;
  return {min(x, y), max(x, y), m.n == 2 ? m.c : m.a};
}
inline int outside(Tag t) { return !old[t.a] + !old[t.b] + !old[t.u]; }
inline int which(Tag t) {
  return old[t.u] ? (old[t.a] ? (old[t.b] ? 0 : t.b) : t.a) : t.u;
}
inline long long key(int x, int y) {
  return (static_cast<long long>(x) << 22) | y;
}
inline State goal;
inline int tariff[N + 1], newvalue[N + 1];
inline Tag types[N + 1];
inline unordered_map<long long, int> codes;
inline void read() {
  setup();
  goal.k = 16;
  goal.n = 31;
  for (int i = 0; i < 31; ++i)
    cin >> goal.v[i];
  for (auto z : seq) {
    fixedterm[z.a] = fixedterm[z.b] = fixedterm[z.c] = 1;
  }
  int n, x;
  cin >> n;
  assert(n == 129);
  for (int i = 0; i < n; ++i) {
    cin >> x;
    assert(x > 0 && x < MAXT);
    old[x] = 1;
  }
  int len;
  cin >> len;
  assert(len == OLD);
  for (int i = 1; i <= N; ++i) {
    int x, y, p;
    cin >> x >> y >> p;
    assert(cin && 0 < x && x < y && y < MAXT);
    int u = join(x, y);
    assert(u > 0);
    types[i] = {x, y, u};
    codes[key(x, y)] = i;
    tariff[i] = p;
    newvalue[i] = which(types[i]);
    assert(outside(types[i]) == int(i > OLD));
    if (i > OLD && fixedterm[newvalue[i]])
      assert(newvalue[i] == 2164243);
  }
  assert(codes.size() == N);
}
struct Arc {
  int v, l;
};
using Edges = vector<vector<Arc>>;
struct Network {
  vector<State> states{{}, first};
  unordered_map<State, int, Hash, Same> ids{{first, 1}};
  Edges out{{{1, codes.at(key(min(loan.a, loan.b), max(loan.a, loan.b)))}}};
  int arcs = 1;
  int add(State &s) {
    auto [p, fresh] = ids.emplace(s, states.size());
    if (fresh)
      states.push_back(s);
    return p->second;
  }
  int positions() const { return int(states.size()); }
  template <class Allow, class Edge>
  bool construct(Allow accept, Edge edge, int bound = 3000000) {
    for (int j = 1; j < positions(); ++j) {
      if (positions() > bound)
        return false;
      out.emplace_back();
      auto s = states[j];
      s.branches(true, [&](State &t, Move z) {
        auto id = normalize(z);
        auto it = codes.find(key(id.a, id.b));
        int tag = it == codes.end() ? 0 : it->second * (z.n == 2 ? 1 : -1);
        edge(j, s, t, z, id, tag);
        if (tag && accept(s, t, z, abs(tag))) {
          t.step();
          int v = add(t);
          out[j].push_back({v, tag});
          ++arcs;
        }
      });
    }
    return true;
  }
};
} // namespace exterior
