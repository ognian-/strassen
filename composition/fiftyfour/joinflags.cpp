// All unions in breadth-first order. Use the complete bit sets as keys.
// Hash collisions only affect running time.
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>
using namespace std;

using key = uint64_t;
using label = uint16_t;
int main() {
  label m, w;
  assert(fread(&m, 2, 1, stdin) == 1 && fread(&w, 2, 1, stdin) == 1);
  vector<key> X(size_t(m) * w), U(w), row(w);
  assert(fread(X.data(), 8, X.size(), stdin) == X.size());
  // Empty has ID 0. No letter is empty.
  constexpr int size = 1 << 18;
  vector<int> slot(size, -1);
  vector<label> D;
  unsigned n = 1;
  for (unsigned u = 0; u < n; u++) {
    for (int x = 0; x < m; x++) {
      const key *a = &U[size_t(u) * w], *b = &X[size_t(x) * w];
      for (int j = 0; j < w; j++)
        row[j] = a[j] | b[j];
      key h = 0;
      for (int j = 0; j < w; ++j)
        h = (h ^ row[j]) * 0x9e3779b185ebca87ULL;
      int k = (h ^ (h >> 32)) & (size - 1);
      while (slot[k] != -1 &&
             memcmp(row.data(), &U[size_t(slot[k]) * w], 8 * w))
        k = (k + 1) & (size - 1);
      if (slot[k] == -1) {
        assert(n < 65535);
        slot[k] = n++;
        U.insert(U.end(), row.begin(), row.end());
      }
      D.push_back(slot[k]);
    }
  }
  assert(fwrite(&n, 4, 1, stdout) == 1);
  assert(fwrite(U.data(), 8, U.size(), stdout) == U.size());
  assert(fwrite(D.data(), 2, D.size(), stdout) == D.size());
}
