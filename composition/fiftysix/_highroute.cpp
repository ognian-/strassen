// Independent on-demand search of the full-rank range.
// No graph, flat, distance table, state cache, or projection metric.
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <utility>
using W = uint32_t;
using I = long long;
struct Row {
  W nz;
  int a[32];
};
static Row table[65536], basis[32];
static W site[16], slot[8], adjacent[16];
static int n, m, d, cap, target, p[16], word[64];
static I nodes;
static I bound;
static bool closed;
static W modrow[65536], binary[32];
static bool mod2;
static bool census;
static bool trace_reduction;

static inline int add_binary(W mask) {
  W v = modrow[mask];
  while (v) {
    int j = __builtin_ctz(v);
    if (!binary[j]) {
      binary[j] = v;
      return j;
    }
    v ^= binary[j];
  }
  return -1;
}

static inline int add(W mask) {
  Row v = table[mask];
  while (v.nz) {
    int t = __builtin_ctz(v.nz);
    const Row &b = basis[t];
    if (!b.nz) {
      basis[t] = v;
      return t;
    }
    I x = b.a[t], y = v.a[t], g = std::gcd(x, y);
    x /= g;
    y /= g;
    W bits = b.nz | v.nz;
    v.nz = 0;
    I buf[32];
    g = 0;
    while (bits) {
      int j = __builtin_ctz(bits);
      bits &= bits - 1;
      I a = buf[j] = v.a[j] * x - b.a[j] * y;
      v.a[j] = 0;
      if (a) {
        v.nz |= W(1) << j;
        if (g != 1)
          g = std::gcd(g, a);
      }
    }
    for (bits = v.nz; bits; bits &= bits - 1) {
      int j = __builtin_ctz(bits);
      I a = buf[j] / g;
      assert(std::abs(a) <= 1000000000);
      v.a[j] = int(a);
    }
  }
  return -1;
}

static inline bool descent(int i) {
  return p[i] > (i + 1 == n ? n + p[0] : p[i + 1]);
}

// The closed problem at seven and eight pairs requires a run of five
// touched residues (the two immovable arcs argument). Disturbed masks
// and as-yet untouched residues need disjoint final blank updates.
static int needed[256];
static void prepare_runs() {
  assert(m == 7 || m == 8);
  for (int s = 0; s < (1 << m); ++s) {
    int best = 5;
    for (int k = 0; k < m; ++k) {
      W req = 0;
      for (int j = 0; j < 5; ++j)
        req |= 1u << ((k + j) % m);
      int a = __builtin_popcount(req & ~s);
      if (a < best)
        best = a;
    }
    needed[s] = best;
  }
}

static bool visit(int t, int cost, int missing, W asleep, W disturbed, W seen) {
  if (++nodes > bound)
    return true;
  if (!missing) {
    std::printf("found %d %d", t, cost);
    for (int k = 0; k < t; ++k)
      std::printf(" %d", word[k]);
    std::puts("");
    return !census;
  }
  int slack = target - t - missing;
  if (closed && __builtin_popcount(disturbed) + needed[seen] > slack)
    return false;
  // A cyclic conjugation can put the first crossing at zero.
  for (int i = 0; i < (t ? n : 1); ++i) {
    W a = W(1) << i;
    if (asleep & a)
      continue;
    int c = cost + (descent(i) ? -1 : 1);
    if (c > cap || (closed && c + t + 1 > target))
      continue;
    int j = (i + 1) % n, h = i % m;
    W newslot = slot[h] ^ site[i] ^ site[j];
    int q = mod2 ? add_binary(newslot) : add(newslot);
    if (q < 0 && !slack)
      continue;
    word[t] = i;
    W next = disturbed & ~(W(1) << h);
    if (newslot != (((W(1) << m) - 1) << (h + 1)))
      next |= W(1) << h;
    std::swap(slot[h], newslot);
    std::swap(site[i], site[j]);
    std::swap(p[i], p[j]);
    if (j == 0) {
      p[i] += n;
      p[j] -= n;
    }
    W kept = asleep & ~adjacent[i];
    if (c == cap) {
      for (W b = kept; b; b &= b - 1) {
        int z = __builtin_ctz(b);
        if (!descent(z))
          kept ^= W(1) << z;
      }
    }
    bool stop = visit(t + 1, c, missing - (q >= 0), kept, next,
                      seen | (W(1) << h));
    if (j == 0) {
      p[i] -= n;
      p[j] += n;
    }
    std::swap(p[i], p[j]);
    std::swap(site[i], site[j]);
    std::swap(slot[h], newslot);
    if (q >= 0)
      basis[q].nz = binary[q] = 0;
    if (stop)
      return true;
    if (trace_reduction)
      asleep |= a;
  }
  return false;
}

int main() {
  int N, r[32], mode;
  assert(std::scanf("%d%d%d", &m, &d, &N) == 3);
  assert(m >= 3 && m <= 8 && d > 0 && d <= 30);
  n = 2 * m;
  int last = 0;
  for (int i = 0; i < d; ++i) {
    assert(std::scanf("%d", &r[i]) == 1);
    if (r[i] > last)
      last = r[i];
  }
  int order[32], k = 0;
  for (int h = last; h >= 0; --h)
    for (int i = 0; i < d; ++i)
      if (r[i] == h)
        order[i] = k++;
  assert(k == d);
  for (int t = 0; t < N; ++t) {
    unsigned code;
    assert(std::scanf("%u", &code) == 1 && code < (1u << n));
    for (int i = 0; i < d; ++i) {
      int v;
      assert(std::scanf("%d", &v) == 1 && std::abs(v) <= 10);
      table[code].a[order[i]] = v;
      if (v)
        table[code].nz |= W(1) << order[i];
      if (v % 2)
        modrow[code] |= W(1) << order[i];
    }
  }
  for (int i = 0; i < n; ++i) {
    p[i] = i;
    site[i] = W(1) << i;
    adjacent[i] = (1u << i) | (1u << ((i + 1) % n)) |
                  (1u << ((i + n - 1) % n)) | (1u << ((i + m) % n));
  }
  for (int i = 0; i < m; ++i)
    slot[i] = ((1u << m) - 1) << (i + 1);
  while (std::scanf("%d%d%d%lld", &cap, &mode, &target, &bound) == 4) {
    assert(cap >= last && target < 64 && target >= d);
    closed = mode & 1;
    mod2 = mode & 2;
    census = mode & 4;
    trace_reduction = !census || (mode & 8);
    nodes = 0;
    if (closed)
      prepare_runs();
    bool stop = visit(0, 0, d, 0, 0, 0);
    std::printf("%d %d %d %lld %s\n", cap, mode, target, nodes,
                !stop ? (census ? "complete" : "excluded")
                      : (nodes > bound ? "limit" : "attained"));
    std::fflush(stdout);
  }
}
