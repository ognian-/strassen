// Labelled-degree construction for edge-minimal non-three-colourable graphs.
// Only the unanchored cores are generated here. Attach the old names later.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <numeric>
#include <utility>
#include <vector>
using namespace std;
constexpr int MAXN = 11;
using Vec = array<int, MAXN>;
int n;
Vec g{}, d{};
uint64_t batches, nodes, solved, rejected, chosen;
map<uint64_t, int> identified;

bool color(const Vec &a, int unseen, int A = 0, int B = 0, int C = 0) {
  if (!unseen)
    return true;
  int i = countr_zero((unsigned)unseen), v = 1 << i, L = unseen ^ v;
  if (!(a[i] & A) && color(a, L, A | v, B, C))
    return true;
  if (A && !(a[i] & B) && color(a, L, A, B | v, C))
    return true;
  return B && !(a[i] & C) && color(a, L, A, B, C | v);
}
bool critical() {
  int full = (1 << n) - 1;
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < i; ++j) {
      if ((g[i] & g[j]) == g[i])
        return false;
    }
  ++solved;
  if (color(g, full))
    return false;
  ++rejected;
  Vec a = g;
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < i; ++j)
      if (a[i] >> j & 1) {
        a[i] ^= 1 << j;
        a[j] ^= 1 << i;
        if (!color(a, full))
          return false;
        a[i] ^= 1 << j;
        a[j] ^= 1 << i;
      }
  return true;
}
void canon() {
  // Maximal edge list in growing greatest-endpoint order. Permutations
  // preserve the given degree blocks. Discard inferior prefixes immediately.
  Vec order{};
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
      if (!(used >> z & 1) && d[z] == d[j]) {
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
  if (identified.count(best))
    assert(identified[best] == count);
  identified[best] = count;
}
bool complete(int k) {
  for (int a = 0; a < k; ++a)
    if (d[a] == d[k]) {
      unsigned diff = (g[a] ^ g[k]) & ~((1u << a) | (1u << k));
      if (diff && !(g[a] >> countr_zero(diff) & 1))
        return false;
    }
  if (n > 4) {
    // No K4 inside a larger critical graph.
    for (int a = 0; a < k; ++a)
      if (g[a] >> k & 1)
        for (int b = 0; b < a; ++b)
          if ((g[a] & g[k]) >> b & 1)
            if ((g[a] & g[k] & g[b]) & ((1 << b) - 1))
              return false;
  }
  return true;
}
void row(int k) {
  ++nodes;
  if (k == n) {
    ++batches;
    if (critical()) {
      ++chosen;
      canon();
    }
    return;
  }
  int need = d[k] - popcount((unsigned)g[k]);
  if (need < 0 || need > n - 1 - k)
    return;
  auto groups = [&](auto &&self, int j, int want) -> void {
    if (want < 0 || want > n - j)
      return;
    if (j == n) {
      if (complete(k))
        row(k + 1);
      return;
    }
    // Remaining names with the same degree and known prefix are
    // interchangeable.
    int e = j + 1;
    while (e < n && d[e] == d[j] && g[e] == g[j])
      ++e;
    int r = d[j] - popcount((unsigned)g[j]);
    if (r < 0 || r > n - 1 - k)
      return;
    int lo = r == n - 1 - k ? e - j : 0, hi = r == 0 ? 0 : min(want, e - j);
    for (int a = 0; a <= hi; ++a) {
      if (a >= lo)
        self(self, e, want - a);
      if (a < hi) {
        g[k] |= 1 << (j + a);
        g[j + a] |= 1 << k;
      }
    }
    for (int a = 0; a < hi; a++) {
      g[k] ^= 1 << (j + a);
      g[j + a] ^= 1 << k;
    }
  };
  groups(groups, k + 1, need);
}
void degrees(int i, int h, int total) {
  if (i == n) {
    if (total % 2 == 0) {
      int a = 0;
      for (int k = 1; k <= n; k++) {
        a += d[k - 1];
        int b = k * (k - 1);
        for (int j = k; j < n; j++)
          b += min(k, d[j]);
        if (a > b)
          return;
      }
      row(0);
    }
    return;
  }
  for (d[i] = 3; d[i] <= h; d[i]++)
    degrees(i + 1, d[i], total + d[i]);
}
int main(int argc, char **argv) {
  int limit = argc == 2 ? atoi(argv[1]) : 10;
  assert(limit >= 4 && limit <= MAXN);
  for (n = 4; n <= limit; ++n) {
    batches = nodes = solved = rejected = chosen = 0;
    identified.clear();
    degrees(0, n - 1, 0);
    printf("%d %lu %lu %lu %lu %lu %zu\n", n, nodes, batches, solved, rejected,
           chosen, identified.size());
    for (auto [g, a] : identified)
      printf("+ %lu %d\n", g, a);
    fflush(stdout);
  }
}
