// Independent exhaustive enumeration of all unordered triples including
// repeats.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std;
int main() {
  uint16_t n, m;
  if (fread(&n, 2, 1, stdin) != 1 || fread(&m, 2, 1, stdin) != 1)
    return 1;
  vector<uint16_t> T(n * m);
  if (fread(T.data(), 2, n * m, stdin) != n * m)
    return 1;
  size_t count = (size_t)m * (m + 1) * (m + 2) / 6;
  vector<uint64_t> A;
  A.reserve(count);
  for (int i = 0; i < m; i++)
    for (int j = 0; j <= i; j++) {
      int p = T[i], q = T[j];
      auto a = T[p * m + j];
      for (int k = 0; k <= j; k++) {
        auto x = a, y = T[p * m + k], z = T[q * m + k], u = T[a * m + k];
        if (x > y)
          swap(x, y);
        if (y > z)
          swap(y, z);
        if (x > y)
          swap(x, y);
        A.push_back((uint64_t(u) << 48) | (uint64_t(x) << 32) |
                    (uint64_t(y) << 16) | z);
      }
    }
  sort(A.begin(), A.end());
  A.resize(unique(A.begin(), A.end()) - A.begin());
  size_t C[4]{};
  for (auto v : A) {
    int u = v >> 48;
    C[3 - ((int(uint16_t(v)) == u) + (int(uint16_t(v >> 16)) == u) +
           (int(uint16_t(v >> 32)) == u))]++;
  }
  printf("%d %d %zu %zu %zu %zu %zu %zu\n", n, m, count, A.size(), C[0], C[1],
         C[2], C[3]);
}
