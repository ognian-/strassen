// Cover all simultaneous signed comparison failures at one four-valent vertex.
// Columns are the six edges 01 02 03 12 13 23. Within each byte the bits
// are the paid residue comparisons. Only the two signs are free.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std;
using Z = uint64_t;
struct Choices {
  Z L[4] = {};
  void add(int v) { L[v / 64] |= Z(1) << (v % 64); }
  bool has(int v) const { return (L[v / 64] >> (v % 64)) & 1; }
  Choices operator&(const Choices &o) const {
    return {{L[0] & o.L[0], L[1] & o.L[1], L[2] & o.L[2], L[3] & o.L[3]}};
  }
};
struct Pair {
  Choices valid, reversed;
  int lo = 50;
};
static Pair pairs[256][256];
static Choices upto[80];
static int cost[256], flip[256], order[256], num, deg;
static vector<Z> need;
static long long centres, ends, quads, claims;
static Z answer;
static int price, optional_mode;
static bool bad[256][256];
static vector<Z> triple[4];
static int missing = -1;
static int verify(Z mask) {
  ++claims;
  int k = 0;
  for (Z y : need) {
    if (!(mask & y)) {
      if (k > 0)
        swap(need[k - 1], need[k]);
      return 0;
    }
    ++k;
  }
  if (optional_mode) {
    int fail = -1;
    for (int h = 0; h < 4; ++h) {
      for (Z x : triple[h])
        if (!(mask & x)) {
          if (fail >= 0)
            return 0;
          fail = h;
          break;
        }
    }
    missing = fail;
  }
  return 1;
}
static void search() {
  for (int ai = 0; ai < num; ++ai) {
    int A = order[ai], a = cost[A];
    if (6 * a >= price)
      break;
    for (int bi = ai; bi < num; ++bi) {
      int B = order[bi], b = cost[B];
      if (2 * (a + 2 * b) >= price)
        break;
      Pair &X = pairs[A][B];
      for (int ci = bi; ci < num; ++ci) {
        int C = order[ci], c = cost[C], m = a + b + c;
        if (2 * m >= price)
          break;
        if (!X.valid.has(C))
          continue;
        ++centres;
        Z root = Z(A) | (Z(B) << 8) | (Z(C) << 16);
        for (int di = 0; di < num; ++di) {
          int D = order[di], d = cost[D];
          // star at 3 has cost >= m
          if (2 * m + d - c >= price)
            break;
          Pair &E = pairs[flip[A]][D];
          Pair &F = pairs[flip[B]][flip[D]];
          int lim = price - 1 - m - d;
          int y = max(m - b - d, F.lo);
          if (max(m - a - d, E.lo) + y > lim)
            continue;
          ++quads;
          auto ok = E.valid & upto[lim - y];
          for (int slot = 0; slot < 4; ++slot) {
            for (Z i = ok.L[slot]; i; i &= i - 1) {
              int R = slot * 64 + __builtin_ctzll(i), e = cost[R];
              if (a + d + e < m)
                continue;
              int maxf = price - 1 - m - d - e;
              int minf = max(y, m - c - e);
              if (minf > maxf)
                continue;
              Pair &H = pairs[flip[C]][flip[R]];
              if (H.lo > maxf)
                continue;
              auto rest = F.valid & H.reversed & upto[maxf];
              for (int s = 0; s < 4; ++s) {
                for (Z t = rest.L[s]; t; t &= t - 1) {
                  int W = s * 64 + __builtin_ctzll(t), f = cost[W];
                  if (f < minf || m + d + e + f >= price)
                    continue;
                  ++ends;
                  Z v = root | (Z(D) << 24) | (Z(R) << 32) | (Z(W) << 40);
                  if (verify(v)) {
                    answer = v;
                    price = m + d + e + f;
                    printf("upper %d %llu %lld %lld\n", price,
                           (unsigned long long)answer, centres, ends);
                    fflush(stdout);
                  }
                }
              }
            }
          }
        }
      }
    }
    printf("first %d %lld %lld %lld\n", A, centres, quads, ends);
    fflush(stdout);
  }
}
int main(int argc, char **argv) {
  assert(argc == 2 || argc == 3);
  optional_mode = argc == 3;
  price = atoi(argv[1]);
  int n;
  int t = scanf("%d%d", &deg, &n);
  assert(t == 2 && deg <= 8 && deg > 0);
  num = 1 << deg;
  for (int i = 0; i < deg; ++i) {
    int w, j;
    t = scanf("%d%d", &w, &j);
    assert(t == 2 && w > 0 && j >= 0 && j < deg);
    for (int k = 0; k < num; ++k)
      if (k >> i & 1) {
        cost[k] += w;
        flip[k] += 1 << j;
      }
  }
  vector<Z> star;
  for (int i = 0; i < n; ++i) {
    unsigned long long m;
    t = scanf("%llu", &m);
    assert(t == 1 && m);
    if (m < (Z(1) << 24))
      star.push_back(m);
    need.push_back(m);
  }
  if (optional_mode) {
    for (int h = 0; h < 4; ++h) {
      int m;
      t = scanf("%d", &m);
      assert(t == 1 && m > 0);
      while (m--) {
        unsigned long long x;
        t = scanf("%llu", &x);
        assert(t == 1 && x);
        triple[h].push_back(x);
      }
    }
    // The 012 face omits port 3. Its star at 0 uses bytes 0 and 1.
    for (int i = 0; i < num; ++i)
      for (int j = 0; j < num; ++j) {
        Z U = i + (j << 8);
        for (Z x : triple[3])
          if (x < 65536 && !(x & U)) {
            bad[i][j] = true;
            break;
          }
      }
  }
  for (int i = 0; i < num; ++i) {
    order[i] = i;
    assert(cost[i] == cost[flip[i]] && flip[flip[i]] == i);
    for (int j = cost[i]; j < 80; ++j)
      upto[j].add(i);
  }
  sort(order, order + num, [](int a, int b) {
    return cost[a] != cost[b] ? cost[a] < cost[b] : a < b;
  });
  int low = 80;
  vector<long long> census(80);
  for (int i = 0; i < num; ++i)
    for (int j = 0; j < num; ++j) {
      Z U = i + (j << 8);
      vector<int> left;
      for (Z x : star)
        if (!(x & U))
          left.push_back(x >> 16);
      Pair &h = pairs[i][j];
      for (int l = 0; l < num; ++l) {
        bool good = !optional_mode || (bad[i][j] + bad[i][l] + bad[j][l] <= 1);
        for (int a : left)
          if (!(a & l)) {
            good = false;
            break;
          }
        if (good) {
          h.valid.add(l);
          h.reversed.add(flip[l]);
          h.lo = min(h.lo, cost[l]);
          int q = cost[i] + cost[j] + cost[l];
          low = min(low, q);
          ++census[q];
        }
      }
    }
  printf("star %zu %d", star.size(), low);
  for (int i = low; i <= 36; ++i)
    printf(" %lld", census[i]);
  puts("");
  fflush(stdout);
  search();
  if (optional_mode)
    printf("missing %d\n", missing);
  printf("end %d %llu %lld %lld %lld %lld\n", price, (unsigned long long)answer,
         centres, quads, ends, claims);
  return 0;
}
