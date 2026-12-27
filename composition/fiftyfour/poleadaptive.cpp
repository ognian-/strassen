// Exact worst-case budget, followed by a preorder certificate.
#include <algorithm>

#include <array>
#include <bit>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std;
using U = uint64_t;
struct Set {
  U v[194];
  unsigned short ix[194];
  int n, sz;
  void begin() { n = sz = 0; }
  void add(int i, U b) {
    if (b) {
      ix[n++] = i;
      v[i] = b;
      sz += popcount(b);
    }
  }
  int first() const { return ix[0] * 64 + countr_zero(v[ix[0]]); }
  int count(const U *bit) const {
    int c = 0;
    for (int j = 0; j < n; ++j) {
      int k = ix[j];
      c += popcount(v[k] & bit[k]);
    }
    return c;
  }
};
Set start;
U flags[38][28][194] = {};
int depth[38] = {};
long long nodes, hits, ct[30], visits;
using W = __uint128_t;
unsigned bits = 24;
vector<W> failed;
vector<int> trace;
unsigned hashkey(W a) {
  U x = (U(a) ^ U(a >> 64) * 0x9E3779B97f4A7C15ULL);
  x ^= x >> 29;
  x *= 0xD6E8FEB86659FD93ull;
  x ^= x >> 32;
  return x & ((1u << bits) - 1);
}
bool go(Set const &s, int t) {
  if (s.sz <= 1)
    return true;
  int skip = t - int(bit_width(unsigned(s.sz - 1)));
  if (skip < 0)
    return false;
  // A nonempty fibre is determined by the paid widths and any one row.
  // Keep exact keys. A hash collision can only evict a failed subproblem.
  W key = s.first();
  unsigned off = 14;
  for (int k = 0; k < 38; ++k) {
    off += depth[k];
    key |= W(1) << (off++);
  }
  unsigned hx = hashkey(key);
  if (failed[hx] == key) {
    ++hits;
    return false;
  }
  struct Choice {
    int score, k, d;
  };
  Choice options[38];
  int no = 0;
  ++nodes;
  visits += s.sz;
  ct[t]++;
  for (int k = 0; k < 38; ++k) {
    // The next informative question must buy through the first different
    // bit. Higher equal bits are charged even if implied by the fibre.
    for (int d = 1; d <= skip + 1; ++d) {
      int w = s.count(flags[k][depth[k] + d]);
      if (w > 0 && w < s.sz) {
        int high = max(w, s.sz - w);
        if (high <= (1 << (t - d)))
          options[no++] = Choice{(high << (d - 1)) * 64 + k, k, d};
        break;
      }
    }
  }
  sort(options, options + no,
       [](Choice a, Choice b) { return a.score < b.score; });
  for (int j = 0; j < no; ++j) {
    auto [score, k, d] = options[j];
    depth[k] += d;
    auto f = flags[k][depth[k]];
    Set x, y;
    x.begin();
    y.begin();
    for (int a = 0; a < s.n; ++a) {
      int i = s.ix[a];
      U z = s.v[i];
      x.add(i, z & f[i]);
      y.add(i, z & ~f[i]);
    }
    auto nb = trace.size();
    trace.push_back(k * 64 + depth[k]);
    bool ok = (x.sz >= y.sz) ? go(x, t - d) && go(y, t - d)
                             : go(y, t - d) && go(x, t - d);
    depth[k] -= d;
    if (ok)
      return true;
    trace.resize(nb);
  }
  failed[hx] = key;
  return false;
}
int main() {
  int n, q;
  if (scanf("%d%d", &n, &q) != 2 || n < 2 || n > 12376 || q != 38)
    return 1;
  start.begin();
  for (int i = 0; i < n; i += 64)
    start.add(i / 64, n - i >= 64 ? ~U(0) : (U(1) << (n - i)) - 1);
  for (int j = 0; j < 38; ++j)
    for (int i = 0; i < n; ++i) {
      unsigned long long x;
      if (scanf("%llu", &x) != 1)
        return 1;
      for (int p = 1; p <= 26; ++p)
        if ((x >> (52 - p)) & 1)
          flags[j][p][i / 64] |= U(1) << (i % 64);
    }
  for (int b = int(bit_width(unsigned(n - 1))); b <= 26; ++b) {
    fill_n(ct, 30, 0);
    nodes = 0;
    hits = 0;
    visits = 0;
    failed.assign(1u << bits, 0);
    bool ok = go(start, b);
    printf("%d %d %lld %lld %lld", b, int(ok), nodes, hits, visits);
    for (int i = 1; i <= b; ++i)
      printf(" %lld", ct[i]);
    puts("");
    if (ok)
      break;
  }
  if (trace.size() + 1 != unsigned(n))
    return 2;
  for (int z : trace)
    printf("%d ", z);
  puts("");
}
