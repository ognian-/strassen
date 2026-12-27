#include <algorithm>
#include <cstdint>
#include <cstdio>
using namespace std;
constexpr int N = 20;
constexpr int L = 2 * N + 3;
int direction[] = {1, L, -1 - L};
int lefts[3];
int used[L * L][3] = {};
int countv[L * L] = {};
int n, m;
char w[N * 3 + 1];
char best[N * 3 + 1];
unsigned long long cnt[2 * N + 1] = {};
long long calls = 0;
void scan(int i, int p, int f) {
  ++calls;
  if (i == 3 * n) {
    cnt[f]++;
    if (f > m) {
      m = f;
      copy_n(w, 3 * n, best);
    }
    return;
  }
  for (int h = 0; h < 3; ++h)
    if (lefts[h]) {
      auto q = p + direction[h];
      w[i] = '0' + h;
      --lefts[h];
      bool new_e = used[p][h]++ == 0, new_v = countv[q]++ == 0;
      scan(i + 1, q, f + new_e - new_v);
      --used[p][h];
      --countv[q];
      ++lefts[h];
    }
}
int main() {
  for (n = 1; n <= 7; ++n) {
    m = 0;
    calls = 0;
    fill_n(cnt, 2 * N + 1, 0);
    fill_n(lefts, 3, n);
    lefts[0]--;
    int p = L * L / 2;
    w[0] = '0';
    used[p][0]++;
    countv[p]++;
    countv[p + 1]++;
    scan(1, p + 1, 0);
    --used[p][0];
    --countv[p];
    --countv[p + 1];
    printf("%d %d %s %lld", n, m, best, calls);
    for (int i = 1; i <= m; ++i)
      printf(" %llu", 3 * cnt[i]);
    puts("");
    fflush(stdout);
  }
}
