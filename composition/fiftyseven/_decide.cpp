// Worst additive cost over all decision trees on one free-comparison class.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <unordered_map>
#include <vector>
using namespace std;
using Z = uint64_t;
struct Set {
  Z a[3] = {0, 0, 0};
  void add(int i) { a[i / 64] |= Z(1) << (i % 64); }
  int count() const {
    return __builtin_popcountll(a[0]) + __builtin_popcountll(a[1]) +
           __builtin_popcountll(a[2]);
  }
  bool operator==(const Set &y) const {
    return a[0] == y.a[0] && a[1] == y.a[1] && a[2] == y.a[2];
  }
  Set operator&(const Set &y) const {
    return {{a[0] & y.a[0], a[1] & y.a[1], a[2] & y.a[2]}};
  }
  Set operator^(const Set &y) const {
    return {{a[0] ^ y.a[0], a[1] ^ y.a[1], a[2] ^ y.a[2]}};
  }
};
struct Hash {
  size_t operator()(const Set &x) const {
    Z a = x.a[0] * 11957185098024138149ULL + x.a[1] * 15975216492477298819ULL +
          x.a[2] * 5221382372383638703ULL;
    a = (a ^ (a >> 30)) * 9737485382140932173ULL;
    return a ^ (a >> 32);
  }
};
struct Bound {
  unsigned char no = 0, yes = 99, choice = 0;
};
struct Column {
  Set S;
  int cost;
};
struct Option {
  Set hit;
  int id, score;
};
static unordered_map<Set, Bound, Hash> memo;
static vector<Column> columns;
static Set truth;
static int maxmemo;
static long long visits;
static bool solve(Set X, int k) {
  Set Y = X & truth;
  int p = Y.count(), n = X.count() - p;
  if (!p || !n)
    return true;
  if (k <= 0)
    return false;
  auto it = memo.find(X);
  bool had = it != memo.end();
  Bound b;
  if (had) {
    b = it->second;
    if (k <= b.no)
      return false;
    if (k >= b.yes)
      return true;
  }
  ++visits;
  Option ops[48];
  int L = 0, E = 0, F = 0;
  for (int i = 0; i < int(columns.size()); ++i) {
    auto t = columns[i];
    if (t.cost > k)
      continue;
    Set v = X & t.S;
    int both = v.count();
    if (!both || v == X)
      continue;
    int a = (v & Y).count(), d = both - a, fac = 3 - t.cost;
    E = max(E, a * fac);
    F = max(F, d * fac);
    ops[L++] = {v, i, 100000 * (a * fac) + d * fac * 100 - i};
  }
  // An all-negative path must cover all true words or all false words.
  // No probe removes more than E/2 or F/2 words of that type per unit.
  if (k * E >= 2 * p || k * F >= 2 * n) {
    sort(ops, ops + L,
         [](const Option &a, const Option &b) { return a.score > b.score; });
    for (int j = 0; j < L; ++j) {
      auto t = ops[j];
      int h = k - columns[t.id].cost;
      if (solve(t.hit, h) && solve(X ^ t.hit, h)) {
        b.yes = k;
        b.choice = t.id;
        memo[X] = b;
        return true;
      }
    }
  }
  b.no = k;
  if (had || int(memo.size()) < maxmemo)
    memo[X] = b;
  return false;
}
static void print(Set X) {
  Set y = X & truth;
  if (!y.count() || y == X) {
    printf(" %d", y == X ? -2 : -1);
    return;
  }
  int i = memo.at(X).choice;
  printf(" %d", i);
  auto hit = X & columns[i].S;
  print(X ^ hit);
  print(hit);
}
int main(int argc, char **argv) {
  assert(argc == 3);
  maxmemo = atoi(argv[1]);
  int n, m;
  while (scanf("%d%d", &n, &m) == 2) {
    assert(0 < n && n <= 192 && m <= 48);
    columns.assign(m, Column());
    memo.clear();
    truth = Set();
    for (auto &t : columns) {
      int r = scanf("%d", &t.cost);
      assert(r == 1 && t.cost > 0 && t.cost < 3);
    }
    Set X;
    for (int j = 0; j < n; ++j) {
      int v;
      unsigned long long h;
      int r = scanf("%d%llu", &v, &h);
      assert(r == 2);
      X.add(j);
      if (v)
        truth.add(j);
      for (int i = 0; i < m; ++i)
        if ((h >> i) & 1)
          columns[i].S.add(j);
    }
    for (int k = 0; k <= atoi(argv[2]); ++k) {
      visits = 0;
      bool good = solve(X, k);
      printf("%d %lld %zu %d", k, visits, memo.size(), int(good));
      if (good)
        print(X);
      puts("");
      fflush(stdout);
      if (good)
        break;
    }
  }
}
