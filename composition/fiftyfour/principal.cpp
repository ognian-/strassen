// Compare all pairs of sorted lists after cancelling common labels.
// Emit one witness per disagreement mask. Python handles the minimal family.
#include <array>
#include <bit>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <unordered_map>
#include <vector>
using Mask = unsigned long long;
struct Pair {
  Mask support;
  int i, j;
};
int main() {
  int n;
  if (scanf("%d", &n) != 1 || n < 1 || n > 20000)
    return 1;
  std::vector<std::array<uint16_t, 38>> a(n);
  std::vector<int> supports(n);
  for (int i = 0; i < n; ++i) {
    if (scanf("%d", &supports[i]) != 1)
      return 1;
    for (auto &x : a[i]) {
      int h;
      if (scanf("%d", &h) != 1 || h < 0 || h >= n)
        return 1;
      x = h;
    }
  }
  std::unordered_map<Mask, Pair> seen;
  long long distinct = 0;
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < i; ++j) {
      if (supports[i] & supports[j])
        continue;
      ++distinct;
      Mask m = 0;
      for (int k = 0; k < 38; ++k)
        if (a[i][k] != a[j][k])
          m |= Mask(1) << k;
      if (!m)
        return 2;
      seen.try_emplace(m, Pair{m, j, i});
    }
  printf("%lld %zu\n", distinct, seen.size());
  for (auto &[m, pr] : seen)
    printf("%llu %d %d\n", m, pr.i, pr.j);
}
