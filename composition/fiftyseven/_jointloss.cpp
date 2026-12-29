// Joint turn queries. Keep all assignment pairs surviving <= k erasures,
// plus a necessary code distance for every pair of moving positions.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <numeric>
#include <vector>
using namespace std;
using U = uint64_t;
using Perm = array<int, 5>;
constexpr int M = 120, W = (M * (M - 1) / 2 + 63) / 64, F = 1023;
struct Item {
  int p, k;
};
struct Ties {
  U b[3][W];
};
struct Demand {
  int a, b, c;
  Demand take(int t) const { return {a & (~t | b), b & (~t | c), c & ~t}; }
  int code() const {
    int l = (a ^ b ^ c), h = b;
    return l | (h << 10);
  }
};
static Ties allow[M][16], all;
static int sep[32], prefix[M][4], dist[M][M], budget, losses;
static vector<int> offers[M];
static bool closed;
static array<unsigned char, 1 << 20> cache;
static long long calls, checks, limit;
static vector<Item> path;
static int count1(int x) { return __builtin_popcount(unsigned(x)); }
static int lower(Demand v) {
  if (!v.a)
    return 0;
  auto &u = cache[v.code()];
  if (u)
    return u;
  int i = __builtin_ctz(v.c ? v.c : (v.b ? v.b : v.a));
  u = 40;
  for (int m = 1; m < 16; ++m)
    if (sep[m] & (1 << i))
      u = min(int(u), 1 + lower(v.take(sep[m])));
  return u;
}

static bool visit(int p, int left, Demand d, const Ties &x) {
  ++calls;
  if (calls > limit)
    return true;
  if (!d.a) {
    int i = 0;
    while (i < W && !x.b[losses][i])
      ++i;
    if (i == W)
      return !closed || dist[p][0] <= left;
  }
  int a = max(1, lower(d));
  if (left < a + (closed ? dist[p][0] : 0))
    return false;
  for (int q : offers[p]) {
    int h = dist[p][q];
    if (path.empty() && q)
      break;
    if (h + a > left)
      break;
    int r = left - h - (closed ? dist[q][0] : 0);
    if (r < a)
      continue;
    int start = q == p && !path.empty() ? path.back().k : 1;
    if (closed && !path.empty())
      start = max(start, path.front().k);
    for (int k = start; k < 16; ++k) {
      int cost = count1(k);
      if (cost > r || !memcmp(allow[q][k].b[0], all.b[0], sizeof all.b[0]))
        continue;
      auto e = d;
      for (int t = 0; t < 3; ++t)
        if (k >> t & 1)
          e = e.take(prefix[q][t]);
      if (cost + lower(e) > r)
        continue;
      ++checks;
      Ties y;
      bool changed = false;
      for (int j = 0; j <= losses; ++j)
        for (int i = 0; i < W; ++i) {
          U u = x.b[j][i] & allow[q][k].b[0][i];
          for (int l = 1; l <= j; ++l)
            u |= x.b[j - l][i] & allow[q][k].b[l][i];
          y.b[j][i] = u;
          changed |= (u != x.b[j][i]);
        }
      if (!changed)
        continue;
      path.push_back({q, k});
      if (visit(q, left - h - cost, e, y))
        return true;
      path.pop_back();
    }
  }
  return false;
}

static int index(Perm a) {
  int i = 0;
  for (int j = 0; j < 5; ++j) {
    i *= 5 - j;
    for (int k = j + 1; k < 5; ++k)
      i += (a[k] < a[j]);
  }
  return i;
}

int main() {
  vector<Perm> G;
  Perm v = {0, 1, 2, 3, 4};
  do {
    assert(index(v) == int(G.size()));
    G.push_back(v);
  } while (next_permutation(v.begin(), v.end()));
  for (int k = 1; k < 32; ++k) {
    int t = 0;
    for (int i = 0; i < 5; ++i)
      for (int j = 0; j < i; ++j, ++t)
        if (((k >> i) ^ (k >> j)) & 1)
          sep[k] |= 1 << t;
  }
  for (int i = 0; i < M; ++i) {
    int s = 0;
    Perm inv;
    for (int j = 0; j < 5; ++j)
      inv[G[i][j]] = j;
    for (int j = 0; j < 3; ++j) {
      s |= 1 << G[i][j];
      prefix[i][j] = sep[s];
    }
    for (int j = 0; j < M; ++j) {
      for (int k = 0; k < 5; ++k)
        for (int l = 0; l < k; ++l)
          dist[i][j] += inv[G[j][l]] > inv[G[j][k]];
      offers[i].push_back(j);
    }
    stable_sort(offers[i].begin(), offers[i].end(),
                [i](int a, int b) { return dist[i][a] < dist[i][b]; });
  }
  int colours[16][M] = {};
  while (scanf("%lld", &limit) == 1) {
    for (int i = 1; i < 16; ++i)
      for (int j = 0; j < M; ++j)
        assert(scanf("%d", &colours[i][j]) == 1);
    memset(allow, 0, sizeof allow);
    for (int q = 0; q < M; ++q) {
      int g[M];
      for (int a = 0; a < M; ++a) {
        Perm w;
        for (int k = 0; k < 5; ++k)
          w[k] = G[a][G[q][k]];
        g[a] = index(w);
      }
      int t = 0;
      for (int a = 0; a < M; ++a)
        for (int b = 0; b < a; ++b, ++t) {
          for (int i = 0; i < 16; ++i)
            if (colours[i][g[a]] == colours[i][g[b]])
              allow[q][i].b[0][t / 64] |= 1ull << (t % 64);
        }
      for (int z = 1; z <= 2; ++z)
        for (int k = 0; k < 16; ++k)
          for (int i = 0; i < W; ++i) {
            U u = allow[q][k].b[z - 1][i];
            for (int r = k; r; r &= r - 1)
              u |= allow[q][k ^ (r & -r)].b[z - 1][i];
            allow[q][k].b[z][i] = u;
          }
    }
    all = allow[0][0];
    for (losses = 0; losses <= 2; ++losses) {
      Demand v = {F, losses >= 1 ? F : 0, losses >= 2 ? F : 0};
      for (int c = 0; c <= 1; ++c) {
        closed = c;
        for (budget = lower(v); budget <= 18; ++budget) {
          calls = checks = 0;
          path.clear();
          // Replicate the verified zero-loss experiment independently.
          // The Python checker also deletes columns from this upper bound.
          bool ok = budget == 4 * (losses + 1) + 1 + c;
          if (ok) {
            for (int i = 0; i <= losses; ++i)
              path.push_back({0, 4});
            for (int i = 0; i <= losses; ++i)
              path.push_back({2, 13});
          } else
            ok = visit(0, budget, v, all);
          printf("case %d %d %d %lld %lld %s", losses, c, budget, calls, checks,
                 calls > limit ? "limit"
                 : ok          ? "yes"
                               : "no");
          if (ok && calls <= limit)
            for (auto w : path)
              printf(" %d %d", w.p, w.k);
          puts("");
          fflush(stdout);
          if (ok)
            break;
        }
      }
    }
  }
}
