// Attach the anchor clique to all possible ordinary critical cores.
// Canonical labels distinguish paid specifications even with several cores.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <functional>
#include <map>
#include <set>
#include <tuple>
#include <utility>
#include <vector>
using namespace std;
using Vec = array<int, 12>;
using Key = tuple<int, int, uint64_t>;
struct Row {
  int aut;
  set<pair<int, uint64_t>> from;
};
map<Key, Row> rows;

void edge(Vec &g, int a, int b) {
  g[a] ^= 1 << b;
  g[b] ^= 1 << a;
}
Vec graph(int n, uint64_t m) {
  Vec g{};
  for (int j = n - 1; j >= 0; --j)
    for (int i = j - 1; i >= 0; --i) {
      if (m & 1)
        edge(g, i, j);
      m >>= 1;
    }
  assert(!m);
  return g;
}

bool search(const Vec &g, int unseen, int X = 0, int Y = 0, int Z = 0) {
  if (!unseen)
    return true;
  int i = countr_zero((unsigned)unseen);
  int v = 1 << i, U = unseen ^ v;
  if (!(X & g[i]) && search(g, U, X | v, Y, Z))
    return true;
  if (X && !(Y & g[i]) && search(g, U, X, Y | v, Z))
    return true;
  return Y && !(Z & g[i]) && search(g, U, X, Y, Z | v);
}
bool pass(const Vec &g, int n) { return search(g, (1 << n) - 1); }

pair<uint64_t, int> canonical(const Vec &g, int n, int p, int anchor) {
  Vec deg{}, seq{}, order{};
  for (int j = 0; j < n; ++j)
    seq[j] = deg[j] = popcount((unsigned)g[j]) + 16 * (anchor >> j & 1);
  sort(seq.begin(), seq.end(), greater<int>());
  assert(seq[p - 1] >= 16 && seq[p] < 16);
  uint64_t best = 0;
  int count = 0;
  auto visit = [&](auto &&self, int j, int used, uint64_t m) -> void {
    if (j == n) {
      if (m > best) {
        best = m;
        count = 0;
      }
      count += m == best;
      return;
    }
    for (int z = 0; z < n; z++)
      if (!(used >> z & 1) && deg[z] == seq[j]) {
        uint64_t v = m;
        for (int i = 0; i < j; ++i)
          v = 2 * v + ((g[z] >> order[i]) & 1);
        if (v < (best >> ((n * (n - 1) - j * (j + 1)) / 2)))
          continue;
        order[j] = z;
        self(self, j + 1, used | (1 << z), v);
      }
  };
  visit(visit, 0, 0, 0);
  assert(count > 0);
  return {best, count};
}
void add(int s, uint64_t mask, int n, int p, int anchor) {
  Vec g = graph(s, mask);
  bool changed = false;
  for (int j = 1; j < n; ++j)
    if (anchor >> j & 1)
      for (int i = 0; i < j; ++i)
        if ((anchor & ~g[j]) >> i & 1) {
          edge(g, i, j);
          changed = true;
        }
  if (changed) {
    for (int i = 1; i < n; ++i)
      for (int j = 0; j < i; ++j) {
        if (!(g[i] >> j & 1) || ((anchor >> i) & (anchor >> j) & 1))
          continue;
        edge(g, i, j);
        if (!pass(g, n))
          return;
        edge(g, i, j);
      }
  }
  auto [z, c] = canonical(g, n, p, anchor);
  auto &item = rows[{n, p, z}];
  assert(!item.aut || item.aut == c);
  item.aut = c;
  item.from.emplace(s, mask);
}
bool split(Vec g, int n, int x, int E) {
  for (int j = 0; j < n; j++)
    if (E >> j & 1) {
      edge(g, x, j);
      edge(g, n, j);
    }
  return pass(g, n + 1);
}
int main() {
  int limit, s;
  unsigned long mask;
  if (scanf("%d", &limit) != 1 || limit > 11)
    return 1;
  while (scanf("%d%lu", &s, &mask) == 2) {
    for (int p : {2, 3}) {
      for (int anchor = 0; anchor < 1 << s; ++anchor) {
        int extra = p - popcount((unsigned)anchor);
        if (extra < 0 || s + extra > limit)
          continue;
        add(s, mask, s + extra, p, anchor | (((1 << extra) - 1) << s));
      }
    }
  }
  for (const auto &[key, item] : rows) {
    auto [n, p, m] = key;
    int opt = 0;
    Vec g = graph(n, m);
    int candidate = 0;
    for (int b = 0; b < (1 << (p * (p - 1) / 2)); b++) {
      Vec copy = g;
      int e = 0;
      for (int j = 1; j < p; j++)
        for (int i = 0; i < j; i++)
          if (!(b >> e++ & 1))
            edge(copy, i, j);
      if (!pass(copy, n))
        candidate |= 1 << b;
    }
    int minimal = 0;
    for (int b = 0; b < 8; b++)
      if (candidate >> b & 1) {
        bool valid = true;
        for (int a = 0; a < b; a++)
          if ((a & b) == a && (candidate >> a & 1))
            valid = false;
        if (valid)
          minimal |= 1 << b;
      }
    assert(minimal);
    int commands = 0, splits = 0;
    vector<pair<int, int>> fails;
    for (int i = 0; i < n; ++i) {
      int free = i < p ? (1 << p) - 1 : 0;
      int L = g[i] & ~free;
      commands += popcount((unsigned)L);
      if (free && L && split(g, n, i, L))
        opt |= 1 << i;
      for (int v = (L - 1) & L; v; v = (v - 1) & L) {
        if (!free && v > (L ^ v))
          continue;
        ++splits;
        if (!split(g, n, i, v))
          fails.emplace_back(i, v);
      }
    }
    assert(commands % 2 == 0);
    printf("%d %d %lu %d %d %d %d %zu", n, p, m, item.aut, commands / 2, opt,
           splits, item.from.size());
    for (auto [k, t] : item.from)
      printf(" %d %lu", k, t);
    printf(" %d %zu", minimal, fails.size());
    for (auto [i, v] : fails)
      printf(" %d %d", i, v);
    puts("");
  }
}
