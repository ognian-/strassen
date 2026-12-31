// Indexed branches of the 630-label signed alphabet, following the
// physical guards in loans.hpp and the aggregate question of LVIII.
#pragma once
#include "../fiftyseven/_exterior.hpp"
namespace st {
using namespace exterior;
using namespace std;
static map<int, vector<int>> opens, splits;
static void prepare() {
  for (int j = 1; j <= exterior::N; j++) {
    auto [a, b, u] = types[j];
    if (protect[a] || protect[b])
      continue;
    opens[a].push_back(j);
    splits[u].push_back(-j);
  }
}
template <class F> void branches(const State &s, F use) {
  if (s.k < 16 && s.missing(seq[s.k])) {
    auto t = seq[s.k];
    auto good = [&](int a) {
      return a != t.a && (t.n == 1 || a != t.b) && !s.owes(a);
    };
    for (int j = 0; j < s.n; j++) {
      int a = s.v[j];
      if (!good(a))
        continue;
      for (int i : opens[a]) {
        auto [x, y, z] = types[i];
        if (s.has(y) && good(y) && !s.blocked(z, a, y))
          use(i);
      }
    }
  }
  for (int j = s.n; j < s.n + s.m; j++) {
    int u = s.v[j];
    if ((j > s.n && s.v[j - 1] == u) || !s.has(u))
      continue;
    for (int i : splits[u]) {
      auto [a, b, z] = types[-i];
      if (!s.blocked(a, u) && !s.blocked(b, u))
        use(i);
    }
  }
}
static void act(State &s, int i) {
  auto [a, b, u] = types[abs(i)];
  if (i > 0) {
    s.act({2, a, b, u});
    s.open(u);
  } else {
    s.close(u);
    s.act({1, u, a, b});
  }
  s.step();
}

static unsigned char outside_label[MAXT];
static int nominal[17];
constexpr int recurring = 2164243;
static void init() {
  exterior::read();
  prepare();
  for (int j = OLD + 1; j <= N; j++) {
    int x = newvalue[j];
    outside_label[x] = 1;
    assert(!goal.has(x));
    if (x != recurring)
      assert(!fixedterm[x]);
  }
  for (int j = 15; j >= 0; --j) {
    auto z = seq[j];
    nominal[j] = nominal[j + 1] + (z.a == recurring) - (z.c == recurring) +
                 (z.b == recurring) * (z.n == 2 ? 1 : -1);
  }
  assert(nominal[first.k] == first.has(recurring));
}
// Return 0 if all exterior counts are settled, the name x if only
// x is unsettled and -1 for two or more.
static int outstanding(const State &s) {
  int x = 0;
  for (int j = 0; j < s.n + s.m; j++) {
    int y = s.v[j];
    if (!outside_label[y] || (j < s.n && y == recurring))
      continue;
    if (x && x != y)
      return -1;
    x = y;
  }
  if (nominal[s.k] != s.has(recurring)) {
    if (x && x != recurring)
      return -1;
    x = recurring;
  }
  return x;
}
static int loans_out(const State &s) {
  int k = 0;
  for (int j = s.n; j < s.n + s.m; ++j)
    k += !old[s.v[j]];
  return k;
}
static vector<int> paid() {
  int n;
  cin >> n;
  assert(cin && n == 130);
  vector<int> q(n);
  for (auto &t : q) {
    cin >> t;
    assert(cin && abs(t) <= OLD);
  }
  return q;
}
} // namespace st
