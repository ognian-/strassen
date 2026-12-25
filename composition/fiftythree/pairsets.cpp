// Orbit representatives for simultaneous Walsh pairs. Width='m' patterns.
// Repetitions are distinguishable in the recursion and canonicalized
// afterwards.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <set>
#include <vector>
using namespace std;

using Matching = array<unsigned char, 8>;
Matching path;
using Perm = array<int, 16>;
vector<Perm> perms;
int m;
set<Matching> seen;
long long visits = 0;
void output() {
  visits++;
  Matching v = path;
  sort(v.begin(), v.end());
  if (m == 8 && !seen.insert(v).second)
    return;
  for (const auto &g : perms) {
    Matching u;
    int pos = 0;
    for (int h : v) {
      int a = g[h / 16], b = g[h % 16];
      u[pos++] = min(a, b) * 16 + max(a, b);
    }
    sort(u.begin(), u.end());
    if (u < v)
      return;
  }
  printf("+");
  for (int h : v)
    printf(" %d", h);
  puts("");
}
void rec(int mask, int n) {
  if (!n) {
    output();
    return;
  }
  int x = __builtin_ctz(mask);
  int seen = 0;
  mask ^= 1 << x;
  for (int e = mask; e; e &= e - 1) {
    int y = __builtin_ctz(e);
    int a = x % m, b = y % m;
    if (a == b || (seen >> b & 1))
      continue;
    seen |= 1 << b;
    path[8 - n] = min(a, b) * 16 + max(a, b);
    rec(mask ^ (1 << y), n - 1);
  }
}
int main() {
  int k;
  while (scanf("%d %d", &m, &k) == 2) {
    perms.resize(k);
    for (auto &g : perms)
      for (int j = 0; j < m; j++)
        assert(scanf("%d", &g[j]) == 1);
    visits = 0;
    seen.clear();
    rec(65535, 8);
    printf("= %lld %zu\n", visits, seen.size());
  }
}
