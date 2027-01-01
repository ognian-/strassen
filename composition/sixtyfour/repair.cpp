// Joint coverage on the entire 910-setting alphabet. Include ties at the
// cutoff.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdio>
#include <set>
#include <vector>
using namespace std;
using W = uint64_t;
constexpr int N = 910, M = 2219, C = (M + 63) / 64, D = (N + 63) / 64;
using Mask = array<W, C>;
using Rows = array<W, D>;
Mask no[N];
Rows hits[M];
Mask combine(const Mask &a, int j) {
  Mask b;
  for (int k = 0; k < C; k++)
    b[k] = a[k] & no[j][k];
  return b;
}
int left_over(const Mask &a, int j) {
  int n = 0;
  for (int k = 0; k < C; k++)
    n += popcount(a[k] & no[j][k]);
  return n;
}
int histogram[M + 1];
int best[2] = {2, 2};
// Keep both exact covers and one short. Any missing final address is freely
// chosen.
void test(const Mask &a, const int *list, int len) {
  int level = len - 3;
  for (int i = 0; i < N; i++) {
    Rows zero, one;
    zero.fill(~W(0));
    zero.back() = (W(1) << (N % 64)) - 1;
    one = zero;
    for (int k = 0; k < C; k++) {
      W r = a[k] & no[i][k];
      while (r) {
        const Rows &h = hits[k * 64 + countr_zero(r)];
        W any = 0;
        for (int u = 0; u < D; u++) {
          one[u] = (one[u] & h[u]) | zero[u];
          zero[u] &= h[u];
          any |= one[u];
        }
        if (!any)
          goto done;
        r &= r - 1;
      }
    }
    for (int g = 0; g < best[level]; g++) {
      const Rows &z = g ? one : zero;
      for (int u = 0; u < D; u++)
        if (z[u]) {
          best[level] = g;
          printf("best %d %d", level, g);
          for (int j = 0; j < len; j++)
            printf(" %d", list[j]);
          printf(" %d %d\n", i, u * 64 + countr_zero(z[u]));
          break;
        }
    }
  done:;
  }
}
int main() {
  for (int a = 0; a < N; a++) {
    char s[M + 1];
    if (scanf("%2219s", s) != 1)
      return 3;
    for (int i = 0; i < M; i++)
      if (s[i] == '1')
        hits[i][a / 64] |= 1ull << (a % 64);
      else
        no[a][i / 64] |= 1ull << (i % 64);
  }
  vector<array<int, 3>> low[M + 1];
  int cap = M, total = 0;
  for (int i = 0; i < N; i++)
    for (int j = 0; j < i; j++) {
      Mask pair = combine(no[i], j);
      for (int k = 0; k < j; k++) {
        int score = left_over(pair, k);
        histogram[score]++;
        if (score > cap)
          continue;
        low[score].push_back({k, j, i});
        total++;
        while (total - histogram[cap] >= 1024) {
          total -= histogram[cap];
          low[cap--].clear();
        }
      }
    }
  set<array<int, 4>> four;
  for (int k = 0; k <= M; k++)
    if (histogram[k]) {
      printf("score %d %d\n", k, histogram[k]);
      if (k > cap)
        continue;
      for (auto t : low[k]) {
        Mask m = combine(combine(no[t[0]], t[1]), t[2]);
        test(m, t.data(), 3);
        int residual[N];
        for (int j = 0; j < N; j++)
          residual[j] = left_over(m, j);
        auto copy = vector<int>(residual, residual + N);
        nth_element(copy.begin(), copy.begin() + 3, copy.end());
        for (int i = 0; i < N; i++)
          if (residual[i] <= copy[3]) {
            array<int, 4> v = {t[0], t[1], t[2], i};
            sort(v.begin(), v.end());
            four.insert(v);
          }
      }
    }
  int best4 = M;
  for (auto v : four) {
    Mask t = combine(combine(no[v[0]], v[1]), v[2]);
    best4 = min(best4, left_over(t, v[3]));
    test(combine(t, v[3]), v.data(), 4);
  }
  printf("counts %d %d %zu %d %d %d\n", cap, total, four.size(), best4, best[0],
         best[1]);
}
