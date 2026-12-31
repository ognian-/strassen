// Stepwise character changes on the two signed eight-link tapes.
// A survivor bit i in s[u] means the history still has at least u switches.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <set>
#include <tuple>
#include <unordered_map>
using namespace std;
using P = uint32_t;
using S = array<P, 9>;
struct Hash {
  size_t operator()(const S &a) const {
    size_t h = 0;
    for (P p : a) {
      if (!p)
        break;
      h = h * 0x918286f314acb77ULL + p;
    }
    return h;
  }
};
int target[32], data_[32][16];
P groups[32], zero[16], match_[17][16][17];
int live = 0;
unordered_map<S, int, Hash> memo[9][17];
unsigned char cache_[1 << 24], compress_[65536];
size_t known = 0;
int field;
// Plus and minus starts are interleaved in each 16-bit half.
inline P rotate(P u, int offset) {
  if (!offset)
    return u;
  P a = u & 0x55555555, b = u & 0xaaaaaaaa;
  int k = offset * 2;
  P left = ((a << k) & 0xffff) | ((a & 0xffff0000) << k) |
           ((a & 0xffff) >> (16 - k)) | ((a >> (16 - k)) & 0xffff0000);
  P right = ((b >> k) & 0xffff0000) | ((b & 0xffff) >> k) |
            ((b & 0xffff0000) << (16 - k)) | ((b << (16 - k)) & 0xffff);
  return left | right;
}
inline bool done(P p) { return !p || !(p & ~groups[__builtin_ctz(p)]); }
// Fresh-gain decisions see only zero status. The first 16 histories
// with equal zero position then become equivalent.
int f(P p) {
  if (done(p))
    return 0;
  auto &r = cache_[(p >> 16) + (compress_[p & 65535] << 16)];
  if (r)
    return r;
  ++known;
  int best = 99;
  for (P x : zero) {
    P a = p & x, b = p & ~x;
    if (!a || !b)
      continue;
    int z = f(a);
    if (z + 1 >= best)
      continue;
    best = min(best, 1 + max(z, f(b)));
  }
  r = best;
  return best;
}

long long trials = 0;
int win(S s, int x, int d) {
  if (done(s[0]))
    return 17;
  if (!d)
    return -1;
  if (x >= 2 && x < 16) {
    for (int i = 0; i <= d; i++)
      s[i] = rotate(s[i], x >> 1);
    x &= 1;
  }
  // An arbitrary remaining gain and two rival nonzero entries can agree.
  if (d == 1 && !field) {
    for (int j = 0; j < 16; j++) {
      P z = zero[j];
      if (!done(s[0] & z))
        continue;
      if (done(s[0] & ~z))
        return j;
      if ((s[1] & ~z) || x == 16)
        continue;
      int t = 1;
      while (t <= 16 && done(s[0] & match_[x][j][t]))
        ++t;
      if (t > 16)
        return j;
    }
    return -1;
  }
  if (s[d] && f(s[d]) > d)
    return -1;
  if (s[d] == s[0])
    return 16;
  auto &db = memo[d][x];
  auto [it, ok] = db.try_emplace(s, -1);
  if (!ok)
    return it->second;
  ++live;
  for (int j = 0; j < (x == 16 && s[0] == ~0u ? 2 : 16); j++) {
    trials++;
    P z = zero[j];
    if (s[0] & z) {
      if ((s[0] & z) == s[0])
        continue;
      S t{};
      for (int u = 0; u < d; u++)
        t[u] = s[u] & z;
      if (win(t, x, d - 1) < 0)
        continue;
    }
    P act = ~z;
    int maxy = x == 16 ? 1 : 16;
    int y = 1;
    for (; y <= maxy; y++) {
      P m = match_[x][j][y];
      if (x != 16 && !(s[0] & m))
        continue;
      S t{};
      for (int u = 0; u < d; u++)
        t[u] = ((s[u + 1] | (s[u] & m)) & act);
      if (win(t, j, d - 1) < 0)
        break;
    }
    if (y > maxy) {
      db[s] = j;
      return j;
    }
  }
  return -1;
}

set<tuple<int, int, S>> sent;
void emit(S s, int x, int d) {
  if (done(s[0]))
    return;
  assert(d > 0);
  if (x >= 2 && x < 16) {
    for (int i = 0; i <= d; i++)
      s[i] = rotate(s[i], x >> 1);
    x &= 1;
  }
  if (!sent.emplace(d, x, s).second)
    return;
  int j = win(s, x, d);
  assert(j >= 0);
  if (j == 16) {
    for (j = 0; j < 16; j++) {
      P p = s[0], z = zero[j];
      if (f(p & z) < d && f(p & ~z) < d)
        break;
    }
    assert(j < 16);
  }
  printf("q %d %d %d", d, x, j);
  for (int i = 0; i <= d; i++)
    printf(" %u", s[i]);
  puts("");
  P z = zero[j];
  S t{};
  for (int u = 0; u < d; u++)
    t[u] = s[u] & z;
  emit(t, x, d - 1);
  for (int y = 1; y <= (x == 16 ? 1 : 16); y++) {
    P m = match_[x][j][y];
    for (int u = 0; u < d; u++)
      t[u] = (s[u + 1] | (s[u] & m)) & ~z;
    emit(t, j, d - 1);
  }
}
int m = 0;
unsigned char prop[496][16];
int w[8];
long long tried;
bool test(int d, int s) {
  for (int i = 0; i < m; i++) {
    int count = 0, last = 0;
    bool bad = true;
    for (int j = 0; j < d; j++) {
      int c = prop[i][w[j]];
      if (c == 17) {
        bad = false;
        break;
      }
      if (c == 0)
        continue;
      if (last && last != c)
        count++;
      if (count > 2 * s) {
        bad = false;
        break;
      }
      last = c;
    }
    if (bad)
      return false;
  }
  return true;
}
bool go(int d, int s, int i) {
  if (i == d) {
    tried++;
    return test(d, s);
  }
  for (int j = 0; j < (i ? 16 : 2); j++) {
    if (i && j == w[i - 1])
      continue;
    w[i] = j;
    if (go(d, s, i + 1))
      return true;
  }
  return false;
}

int main(int argc, char **argv) {
  assert(argc == 4);

  field = atoi(argv[1]);
  int sw = atoi(argv[2]), d = atoi(argv[3]);
  for (int i = 0; i < 32; i++) {
    int u, v;
    assert(scanf("%d%d", &u, &v) == 2);
    target[i] = field ? v : u;
    for (int j = 0; j < 16; j++) {
      assert(scanf("%d", &data_[i][j]) == 1);
      if (!data_[i][j])
        zero[j] |= 1u << i;
    }
  }
  for (int i = 0; i < 32; i++) {
    for (int k = 0; k < 32; k++)
      if (target[i] == target[k])
        groups[i] |= 1u << k;
    for (int x = 0; x <= 16; x++)
      for (int j = 0; j < 16; j++)
        for (int y = 1; y <= 16; y++)
          if (x == 16 || data_[i][x] * y % 17 == data_[i][j])
            match_[x][j][y] |= 1u << i;
  }
  for (int i = 1; i < 65536; i++)
    for (int j = 0; j < 8; j++)
      if (i & zero[j * 2])
        compress_[i] |= 1 << j;
  if (sw < 0) {
    for (int i = 0; i < 32; i++)
      for (int k = 0; k < i; k++)
        if (target[i] != target[k]) {
          for (int j = 0; j < 16; j++) {
            int x = data_[i][j], y = data_[k][j];
            if (!!x != !!y)
              prop[m][j] = 17;
            else if (x)
              for (int z = 1; z < 17; z++)
                if (x * z % 17 == y)
                  prop[m][j] = z;
          }
          m++;
        }
    bool ok = go(d, -sw, 0);
    printf("fixed %d %d %d %lld %d", field, -sw, d, tried, ok);
    if (ok)
      for (int j = 0; j < d; j++)
        printf(" %d", w[j]);
    puts("");
    return 0;
  }
  assert(0 <= sw && sw <= d && d <= 8);
  S root{};
  for (int u = 0; u <= sw; u++)
    root[u] = ~0u;
  int a = win(root, 16, d);
  printf("%d %d %d %d %d %zu %lld\n", field, sw, d, a, live, known, trials);
  if (a >= 0)
    emit(root, 16, d);
}
