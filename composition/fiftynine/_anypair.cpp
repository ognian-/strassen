// Extra labels include arbitrarily named pairs on the first payment.
#include "_signed538.hpp"
// LEGACY_BANKCUT
namespace more {
using namespace st;
using namespace std;
struct Slot {
  State s;
  int i, count;
};
struct Signature {
  size_t operator()(const Slot &x) const {
    return Hash()(x.s) + x.i * 16384139ULL + x.count * 0x9e3779b97f4a7c15ull;
  }
};
struct Equal {
  bool operator()(const Slot &a, const Slot &b) const {
    return a.i == b.i && a.count == b.count && Same()(a.s, b.s);
  }
};
static vector<Tag> extra;
static map<int, vector<int>> joinAt, payAt;
static Tag get(int i) { return i <= 630 ? types[i] : extra[i - 631]; }
#ifdef FORTY
#include "_forty.hpp"
#endif
static void run(int limit, int trial) {
  st::init();
  int n;
  cin >> n;
  assert(cin && n > 0);
  extra.resize(n);
  for (int j = 0; j < n; j++) {
    auto &[a, b, u] = extra[j];
    cin >> a >> b >> u;
    assert(cin && join(a, b) == u && a < b && outside(extra[j]) >= 2 &&
           !protect[a] && !protect[b]);
    joinAt[a].push_back(631 + j);
    payAt[u].push_back(631 + j);
  }
  ledger::Tape g;
  g.start = 0;
  g.E = {{0, 1, codes.at(key(min(loan.a, loan.b), max(loan.a, loan.b)))}};
  deque<Slot> V{{}, {first, 0, 0}};
  unordered_map<Slot, int, Signature, Equal> ids{{V[1], 1}};
  set<int> seen;
  int high = 0, last = 0;
  for (int j = 1; j < int(V.size()); j++) {
    if (int(V.size()) > limit) {
      cout << "ceiling " << j << " " << V.size() << " " << g.E.size() << endl;
      return;
    }
    const auto &v = V[j];
    auto &s = v.s;
    auto take = [&](int i) {
      if (v.i && abs(i) > OLD && abs(i) != v.i)
        return;
      auto w = v;
      if (abs(i) > OLD) {
        w.count += i > 0 ? 1 : -1;
        w.i = w.count ? abs(i) : 0;
        high = max(high, abs(w.count));
        seen.insert(abs(i));
      }
      if (abs(i) <= 630)
        act(w.s, i);
      else {
        auto [a, b, u] = get(abs(i));
        if (i > 0) {
          w.s.act({2, a, b, u});
          w.s.open(u);
        } else {
          w.s.close(u);
          w.s.act({1, u, a, b});
        }
        w.s.step();
      }
      auto [it, ok] = ids.emplace(w, V.size());
      if (ok)
        V.push_back(w);
      int tag = abs(i) > 630 ? (i > 0 ? 311 : -311) : i;
      g.E.push_back({j, it->second, tag});
    };
    branches(s, take);
    auto test = [&](int i) {
      auto [x, y, z] = get(abs(i));
      if (i < 0) {
        if (s.has(z) && s.owes(z) && !s.blocked(x, z) && !s.blocked(y, z))
          take(i);
      } else if (s.k < 16 && s.missing(seq[s.k])) {
        auto a = seq[s.k];
        auto good = [&](int u) {
          return u != a.a && (a.n == 1 || u != a.b) && s.has(u) && !s.owes(u);
        };
        if (good(x) && good(y) && !s.blocked(z, x, y))
          take(i);
      }
    };
    if (v.i > 630) {
      test(v.i);
      test(-v.i);
    }
    if (!v.i) {
      for (int k = 0; k < s.n; k++)
        for (int u : joinAt[s.v[k]])
          test(u);
      for (int k = s.n; k < s.n + s.m; k++)
        if (k == s.n || s.v[k] != s.v[k - 1])
          for (int u : payAt[s.v[k]])
            test(-u);
    }
    last += v.i > 630;
  }
  g.n = int(V.size());
  g.finish = ids.at({goal, 0, 0});
  cout << "graph " << g.n << " " << g.E.size() << " " << last << " "
       << seen.size() << " " << high << endl;
  cout << "labels";
  for (int i : seen)
    cout << " " << i;
  cout << endl;
#ifdef FORTY
  remaining(g, V);
  return;
#endif
  V.clear();
  ids.clear();
  g.build();
  unit = 1;
  depth = trial;
  if (!g.cut(2 * depth, 2 * depth, false))
    return;
  unit = 2;
  for (int i = 1; i <= 630; i++) {
    int t = exterior::tariff[i];
    if (i == 142)
      t = -5;
    if (i == 259)
      t = -8;
    ledger::z[630 + i] = t;
    ledger::z[630 - i] = -t;
    R x = i * R(0x9e3779b97f4a7c15ull);
    for (int k = 0; k < 4; k++)
      x = (x ^ (x >> 31)) * R(0xbf58476d1ce4e5b9ull);
    residue[i] = x;
  }
  budget = unit * 2 * depth;
  if (!g.cut(budget, 2 * depth, false))
    return;
  stop = 4000000;
  test(g, 70);
}
} // namespace more
int main(int argc, char **argv) {
  assert(argc == 3);
  more::run(atoi(argv[1]), atoi(argv[2]));
}
