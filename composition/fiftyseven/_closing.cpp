// Two ends of a closed journey. Pivot arithmetic from LVI _highroute.cpp.
#include <algorithm>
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
static W adjacent[16];
static int n, m, d, cap, target, path[2][80], answer[80];
static I nodes, bound;
static W modrow[65536], binary[32], shifted[32];
static Row shifted_basis[32];
static int level2[2];
static bool mod2, plain, one, physical, census, orbit;
static inline int add_binary(W mask, W *columns = binary) {
  W v = modrow[mask];
  while (v) {
    int j = __builtin_ctz(v);
    if (!columns[j]) {
      columns[j] = v;
      return j;
    }
    v ^= columns[j];
  }
  return -1;
}

static inline int add(W mask, Row *columns = basis) {
  Row v = table[mask];
  while (v.nz) {
    int t = __builtin_ctz(v.nz);
    const Row &b = columns[t];
    if (!b.nz) {
      columns[t] = v;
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

struct Front {
  int p[16], inv[16], length, t;
  W site[16], slot[8], asleep;
  inline int at(int i) const { return i == n ? n + p[0] : p[i]; }
  inline int position(int a) const { return a + inv[(a + 2 * n) % n]; }
  inline bool down(int i) const { return p[i] > at(i + 1); }
  // A swap is its own inverse, also on the lifted seam.
  inline void swap(int i, int j, int h) {
    slot[h] ^= site[i] ^ site[j];
    int a = __builtin_ctz(site[i]), b = __builtin_ctz(site[j]);
    ++inv[a];
    --inv[b];
    std::swap(site[i], site[j]);
    std::swap(p[i], p[j]);
    if (j == 0) {
      p[i] += n;
      p[j] -= n;
    }
  }
  void start() {
    length = t = asleep = 0;
    for (int i = 0; i < n; ++i) {
      p[i] = i;
      inv[i] = 0;
      site[i] = 1u << i;
    }
    for (int i = 0; i < m; ++i)
      slot[i] = ((1u << m) - 1) << (i + 1);
  }
} F[2];

static int needed[256];
static void runs() {
  int g = m % 2 ? m - 2 : m == 6 ? 2 : m - 3;
  for (int s = 0; s < (1 << m); ++s) {
    int best = g;
    for (int i = 0; i < m; ++i) {
      W req = 0;
      for (int j = 0; j < g; ++j)
        req |= 1u << ((i + j) % m);
      best = std::min(best, __builtin_popcount(req & ~s));
    }
    needed[s] = best;
  }
}
static int found;
// The second origin follows the first crossing of the word. At all orders
// only the inversion of its two affected labels has changed.
static inline int turn(Front &x, int i, int j, int sign) {
  return (x.site[i] | x.site[j]) == 3 ? -sign : sign;
}
template <bool joint>
static bool visit(int t, int gap, int missing, W diff, W seen, W used,
                  int other) {
  if (++nodes > bound)
    return true;
  if (gap == 0 && missing == 0 && (!joint || other == 0)) {
    int seam = physical ? n - 1 : __builtin_ctz(~used);
    assert(seam < n);
    found = t;
    for (int k = 0; k < t; ++k) {
      int a = k < F[0].t ? path[0][k] : path[1][t - k - 1];
      answer[k] = (a + n - 1 - seam) % n;
    }
    if (census) {
      std::printf("root");
      for (int k = 0; k < found; ++k)
        std::printf(" %d", answer[k]);
      std::puts("");
      return false;
    }
    return true;
  }
  int slack = target - t - (joint ? std::max(missing, other) : missing);
  if (slack < __builtin_popcount(diff) + needed[seen])
    return false;
  int b = one ? 0 : t % 2;
  Front &x = F[b], &y = F[1 - b];
  W orig = x.asleep, skip = orig;
  int from = physical ? n - 1 : t ? n : 1;
  W options = ((1u << from) - 1) & ~orig;
  if (orbit && t < 4) {
    // At depth one, reflect around the first edge. At depth two,
    // a diametral or equal pair of outer edges is still reflection-fixed.
    // Reversing time and reflecting in the midpoint exchanges the two arms.
    if (t == 1 || (t == 2 && !(path[1][0] % m)))
      options &= (1u << (m + 1)) - 1;
    if (t == 3) {
      int end = path[1][0], second = path[0][1];
      for (W h = options; h; h &= h - 1) {
        int i = __builtin_ctz(h);
        if (second > (end - i + n) % n ||
            (!(end % m) && second > (i - end + n) % n))
          options ^= 1u << i;
      }
    }
  }
  if (joint && t == 1 && !physical) {
    // Reflect in the first edge, fixing it and the origin just after it.
    options &= (1u << (m + 1)) - 1;
    // At 16 sites an equal final crossing leaves at most the 40-move
    // middle word at the shifted origin. Both remaining answers are zero.
    if (m == 8 && target == 42)
      options &= ~1u;
  }
  while (options) {
    int i = __builtin_ctz(options), j = i + 1 == n ? 0 : i + 1, h = i % m;
    W a = 1u << i, z = 1u << h;
    options &= options - 1;
    int sign = x.down(i) ? -1 : 1;
    if (x.length + sign > cap || (used | a) == ((1u << n) - 1))
      continue;
    int change = joint ? turn(x, i, j, sign) : 0;
    if (joint && level2[b] + change > cap)
      continue;
    int dist = gap + (y.position(x.p[i]) > y.position(x.at(i + 1)) ? -1 : 1);
    if (dist > target - t - 1)
      continue;
    W mask = x.slot[h] ^ x.site[i] ^ x.site[j];
    W changed = (diff & ~z) | (mask != y.slot[h] ? z : 0);
    int spare = slack - __builtin_popcount(changed) - needed[seen | z];
    if (spare < 0)
      continue;
    int pivot = mod2 ? add_binary(mask) : add(mask);
    if (!spare && pivot < 0 && (!joint || missing >= other))
      continue;
    int pv2 = -1;
    if (joint) {
      W v = (mask & 3) == 1 || (mask & 3) == 2 ? mask ^ 3 : mask;
      pv2 = mod2 ? add_binary(v, shifted) : add(v, shifted_basis);
      if (!spare && other >= missing && pv2 < 0) {
        if (pivot >= 0)
          basis[pivot].nz = binary[pivot] = 0;
        continue;
      }
      level2[b] += change;
    }
    path[b][x.t++] = i;
    x.swap(i, j, h);
    x.length += sign;
    x.asleep = skip & ~adjacent[i];
    if (x.length == cap || (joint && level2[b] == cap)) {
      for (W r = x.asleep; r; r &= r - 1) {
        int l = __builtin_ctz(r);
        if ((x.length == cap && !x.down(l)) ||
            (joint && level2[b] == cap &&
             turn(x, l, l + 1 == n ? 0 : l + 1, x.down(l) ? -1 : 1) == 1))
          x.asleep ^= 1u << l;
      }
    }
    bool stop = visit<joint>(t + 1, dist, missing - (pivot >= 0), changed,
                             seen | z, used | a, other - (pv2 >= 0));
    if (joint) {
      level2[b] -= change;
      if (pv2 >= 0)
        shifted_basis[pv2].nz = shifted[pv2] = 0;
    }
    x.length -= sign;
    x.swap(i, j, h);
    --x.t;
    x.asleep = orig;
    if (pivot >= 0)
      basis[pivot].nz = binary[pivot] = 0;
    if (stop)
      return true;
    if (!plain)
      skip |= a;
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
    adjacent[i] = (1u << i) | (1u << ((i + 1) % n)) |
                  (1u << ((i + n - 1) % n)) | (1u << ((i + m) % n));
  }

  runs();
  while (std::scanf("%d%d%d%lld", &cap, &mode, &target, &bound) == 4) {
    assert(cap >= last && target < 80 && target % 2 == 0);
    mod2 = mode & 1;
    one = mode & 2;
    plain = mode & 4;
    physical = mode & 8;
    census = mode & 16;
    orbit = mode & 64;
    assert(!orbit || (!one && !census && !physical && !(mode & 32)));
    nodes = 0;
    found = -1;
    F[0].start();
    F[1].start();
    level2[0] = level2[1] = 1;
    assert(!(mode & 32) || (m % 2 == 0 && !one));
    bool stop = (mode & 32) ? visit<true>(0, 0, d, 0, 0, 0, d)
                            : visit<false>(0, 0, d, 0, 0, 0, 0);
    std::printf("%d %d %d %lld %s", cap, mode, target, nodes,
                !stop           ? (census ? "complete" : "excluded")
                : nodes > bound ? "limit"
                                : "attained");
    for (int k = 0; !census && k < found; ++k)
      std::printf(" %d", answer[k]);
    std::puts("");
    std::fflush(stdout);
  }
  return 0;
}
