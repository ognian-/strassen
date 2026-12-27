// All shortest fixed panels, including repeated questions if needed.
// Input contains all pair obligations split between triples and other
// questions.
#include <cstdint>
#include <cstdio>
#include <vector>

#include <bit>
#include <cassert>
#include <cstdlib>

using U = uint64_t;
struct Req {
  U triples, rest;
  int group;
};
std::vector<Req> all;
std::vector<int> cap;
int M, D, K;
long long visits[20] = {}, calls[20] = {}, cut[3] = {};
struct Task {
  U mask;
  int need, group;
};
Task lists[16][3300];
int perm[720][20];
int mult[20] = {};
int other[37] = {};
void add(int t, int n, U live) {
  calls[t]++;
  if (!n) { // Any early cover would refute minimality.
    if (t)
      std::abort();
    for (int i = 0; i < 20; ++i)
      printf("%d", mult[i]);
    for (int i = 0; i < 37; ++i)
      printf("%d", other[i]);
    puts("");
    return;
  }
  if (t == 0)
    return;
  int lower[64] = {}, total = 0;
  int gap = 400;
  U choices = 0, used = 0;
  for (int i = 0; i < n; ++i) {
    auto [b, d, g] = lists[t][i];
    U m = live & b;
    int w = std::popcount(m);
    if (!w || d > t) {
      cut[0]++;
      return;
    }
    // Every remaining selection must serve this row.
    if (d == t) {
      live = m;
    }
    // Greedily accumulate mutually disjoint demands.
    if (!(used & m)) {
      used |= m;
      total += d;
      if (total > t) {
        cut[1]++;
        return;
      }
    }
    lower[g] += d;
    if (lower[g] > t * cap[g]) {
      cut[2]++;
      return;
    }
    if (w * 6 / d < gap) {
      gap = w * 6 / d;
      choices = m;
    }
  }
  // Branch on the first selected supporter of an unsatisfied row.
  // The same question can serve again. Exclude it only in later siblings.
  for (U p = choices & live; p; p &= p - 1) {
    U b = p & (-p);
    int q = 0;
    for (int i = 0; i < n; ++i) {
      Task a = lists[t][i];
      a.need -= !!(a.mask & b);
      if (a.need)
        lists[t - 1][q++] = a;
    }
    other[std::countr_zero(b)]++;
    add(t - 1, q, live);
    other[std::countr_zero(b)]--;
    live ^= b;
  }
  return;
}
void visit(int dep, int start, U chosen) {
  int nd = M - dep;
  visits[dep]++;
  if (dep >= K) {
    int n = 0, lower[64] = {};
    bool ok = true;
    for (auto [b, m, g] : all) {
      int d = D - std::popcount(b & chosen);
      if (d <= 0)
        continue;
      lower[g] += d;
      if (d > nd || lower[g] > nd * cap[g]) {
        ok = false;
        break;
      }
      lists[nd][n++] = {m, d, g};
    }
    if (ok)
      add(nd, n, ~U(0));
  }
  if (!nd)
    return;
  for (int i = start; i < 20; ++i) {
    if (mult[i] == D)
      continue;
    mult[i]++;
    bool root = true;
    // A lexicographically least sorted list has a least prefix.
    // Compare multiplicity, largest first.
    for (int p = 0; p < 720; ++p) {
      int j = 0;
      while (j < 20 && mult[perm[p][j]] == mult[j])
        ++j;
      if (j < 20 && mult[perm[p][j]] > mult[j]) {
        root = false;
        break;
      }
    }
    if (root)
      visit(dep + 1, i, chosen | (U(1) << (3 * i + mult[i] - 1)));
    --mult[i];
  }
  return;
}
int main() {
  int n, h;
  if (scanf("%d%d%d%d%d", &M, &D, &K, &n, &h) != 5)
    std::abort();
  assert(n <= 3300 && h < 64 && M <= 15 && D <= 3);
  for (int i = 0; i < h; ++i) {
    int u;
    if (scanf("%d", &u) != 1)
      std::abort();
    cap.push_back(u);
  }
  for (int i = 0; i < n; ++i) {
    unsigned int x;
    unsigned long long y;
    int g;
    if (scanf("%u%llu%d", &x, &y, &g) != 3)
      std::abort();
    U b = 0;
    for (int j = 0; j < 20; ++j)
      if ((x >> j) & 1)
        b |= U(7) << (3 * j);
    all.push_back({b, y, g});
  }
  for (auto &row : perm)
    for (int &u : row)
      if (scanf("%d", &u) != 1)
        std::abort();
  visit(0, 0, 0);
  puts("counts");
  for (int d = 0; d <= M; ++d)
    printf("%lld %lld\n", visits[d], calls[d]);
  for (auto c : cut)
    printf("%lld ", c);
  printf("\n");
}
