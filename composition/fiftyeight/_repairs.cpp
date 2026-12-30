// Positive pilot only. Binary screening of local changes to a paid word.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <random>
using namespace std;
using Word = array<int, 64>;
unsigned rows[65536];
int cap, n;
int score(Word &w) {
  unsigned base[30]{};
  int p[16], h = 0, excess = 0, rank = 0;
  unsigned col[8];
  for (int j = 0; j < 16; ++j)
    p[j] = j;
  for (int j = 0; j < 8; ++j)
    col[j] = 255u << j;
  for (int z = 0; z < n; ++z) {
    int i = w[z];
    int a = p[i], b = p[i + 1];
    h += a < b ? 1 : -1;
    swap(p[i], p[i + 1]);
    if (h > cap)
      excess += h - cap;
    auto &c = col[(i + 1) & 7];
    c ^= (1u << a) | (1u << b);
    unsigned v = rows[c];
    while (v) {
      int t = __builtin_ctz(v);
      if (!base[t]) {
        base[t] = v;
        ++rank;
        break;
      }
      v ^= base[t];
    }
  }
  return (30 - rank) * 10 + excess * 3;
}
int main() {
  int m;
  if (scanf("%d", &m) != 1)
    return 1;
  for (int j = 0; j < m; ++j) {
    unsigned k, r;
    if (scanf("%u%u", &k, &r) != 2)
      return 1;
    rows[k] = r;
  }
  int start, steps, rep;
  while (scanf("%d%d%d%d%d", &cap, &n, &start, &steps, &rep) == 5) {
    Word initial{};
    for (int i = 0; i < start; ++i)
      if (scanf("%d", &initial[i]) != 1)
        return 1;
    if (!rep) {
      // Delete at most three crossings and insert at most one.
      // Permit changes of the terminal order.
      long long tries = 0, hits = 0;
      int best = 4096;
      Word v = initial;
      auto dfs = [&](auto &run, int i, int k, int budget) -> void {
        if (start - i + budget < n - k || start - i - (n - k) > 3)
          return;
        if (k == n) {
          ++tries;
          int q = score(v);
          if (q == 0)
            ++hits;
          if (q < best || (!q && hits <= 100)) {
            best = q;
            printf("try %d %d %d ", cap, n, q);
            for (int j = 0; j < n; ++j)
              printf(" %d", v[j]);
            printf("\n");
          }
          return;
        }
        if (i < start) {
          v[k] = initial[i];
          run(run, i + 1, k + 1, budget);
          run(run, i + 1, k, budget);
        }
        if (budget)
          for (int j = 0; j < 15; ++j) {
            v[k] = j;
            run(run, i, k + 1, 0);
          }
      };
      dfs(dfs, 0, 0, 1);
      printf("total %d %d %lld %lld\n", cap, n, tries, hits);
      fflush(stdout);
      continue;
    }
    mt19937 gen(155 + cap);
    auto r = [&](int limit) { return int(gen() % limit); };
    int best = 9999;
    for (int j = 0; j < rep; ++j) {
      Word w = initial;
      for (int k = start; k > n; --k) {
        int take = r(k);
        for (int i = take; i + 1 < k; ++i)
          w[i] = w[i + 1];
      }
      int a = score(w);
      for (int t = 0; t < steps; ++t) {
        Word v = w;
        int i = r(n), k = r(n);
        if (k < i)
          swap(k, i);
        switch (r(9)) {
        case 0:
          reverse(v.begin() + i, v.begin() + k + 1);
          break;
        case 1:
          swap(v[i], v[k]);
          break;
        case 2:
          rotate(v.begin() + i, v.begin() + k, v.begin() + k + 1);
          break;
        case 3:
          rotate(v.begin() + i, v.begin() + i + 1, v.begin() + k + 1);
          break;
        case 4:
          v[i] = r(15);
          break;
        case 5:
          v[k] = r(15);
          break;
        case 6:
          v[k] = w[r(n)];
          break;
        case 7:
          v[i] = w[r(n)];
          break;
        default:
          if (i + 1 < n)
            swap(v[i], v[i + 1]);
          break;
        }
        int q = score(v);
        if (q < best) {
          best = q;
          printf("%d %d %d %d %d", cap, n, q, j, t);
          for (int l = 0; l < n; ++l)
            printf(" %d", v[l]);
          printf("\n");
          fflush(stdout);
          if (q == 0)
            break;
        }
        double temp = .45 + 3.1 * (1. - double(t) / steps);
        if (q <= a ||
            (q < a + 60 && r(1000000) < 1000000 * exp((a - q) / temp)))
          w = v, a = q;
      }
      if (!best)
        break;
    }
  }
}
