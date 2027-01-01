// Cover all simultaneous signed obligations with three freely reassigned roles.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
using namespace std;
using W = uint64_t;
constexpr int N = 910, M = 2219, C = (M + 63) / 64, D = (N + 63) / 64;
using Mask = array<W, C>;
using Rows = array<W, D>;
Mask no[N];
Rows hits[M];
int anchor[7];
int main() {
  for (int &i : anchor)
    if (scanf("%d", &i) != 1)
      return 2;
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
  for (unsigned s = 1; s < 128; s++) {
    if (popcount(s) != 2 && popcount(s) != 3)
      continue;
    Mask base{};
    base.fill(~W(0));
    for (int j = 0; j < 7; j++)
      if (s >> j & 1)
        for (int w = 0; w < C; w++)
          base[w] &= no[anchor[j]][w];
    // Count nonempty words. Only zero vs nonzero is used.
    int tally = 0;
    for (int a = 0; a < N; a++) {
      Mask x;
      for (int w = 0; w < C; w++)
        x[w] = base[w] & no[a][w];
      for (int b = a + 1; b < N; b++) {
        Rows active;
        active.fill(~W(0));
        for (int w = 0; w < C; w++) {
          W z = x[w] & no[b][w];
          while (z) {
            int i = w * 64 + countr_zero(z);
            W any = 0;
            for (int j = 0; j < D; j++)
              any |= active[j] &= hits[i][j];
            if (!any)
              goto reject;
            z &= z - 1;
          }
        }
        for (int j = 0; j < D; j++)
          if (active[j]) {
            if (++tally == 1)
              printf("hit %u %d %d %d\n", s, a, b,
                     j * 64 + countr_zero(active[j]));
          }
      reject:;
      }
    }
    printf("%u %d\n", s, tally);
  }
}
