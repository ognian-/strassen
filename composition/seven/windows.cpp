// Exact binary certificates in independent companion coordinates for 23-slot
// hosts. Input: number of slots to choose, then 23 triples of 9-bit columns per
// host.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>

using U = unsigned;
using Matrix = __uint128_t;
struct Basis {
  U pivot[24] = {};
  int rank = 0;
  void add(U x) {
    while (x) {
      int i = 31 - __builtin_clz(x);
      if (!pivot[i]) {
        pivot[i] = x;
        rank++;
        return;
      }
      x ^= pivot[i];
    }
  }
};
Matrix outer(U x, U y) {
  Matrix r = 0;
  while (x) {
    r |= Matrix(y) << (9 * __builtin_ctz(x));
    x &= x - 1;
  }
  return r;
}
int mrank(Matrix x) {
  Basis b;
  for (; x; x >>= 9)
    b.add(x & 511);
  return b.rank;
}
bool one(Matrix x) {
  if (!x)
    return false;
  while (!(x & 511))
    x >>= 9;
  U r = x & 511;
  for (x >>= 9; x; x >>= 9)
    if ((x & 511) && (x & 511) != r)
      return false;
  return true;
}
struct Cut {
  Matrix companion[23];
  U slot[9] = {};
  std::vector<uint8_t> cache;
  void init(U a[23][3], int m) {
    for (int j = 0; j < 23; j++) {
      companion[j] = outer(a[j][(m + 1) % 3], a[j][(m + 2) % 3]);
      for (int i = 0; i < 9; i++)
        slot[i] |= ((a[j][m] >> i) & 1) << j;
    }
    cache.resize(1 << 23);
  }
  Matrix matrix(U x) const {
    Matrix y = 0;
    while (x) {
      y ^= companion[__builtin_ctz(x)];
      x &= x - 1;
    }
    return y;
  }
  int rank(U x) {
    auto &r = cache[x];
    if (!r)
      r = mrank(matrix(x));
    assert(r);
    return r;
  }
  Basis basis(U mask) const {
    Basis b;
    for (auto x : slot)
      b.add(x & mask);
    return b;
  }
  // If W is spanned by rank-one points in W+<a>, its coordinates must
  // be spanned by the inside points and all w for which a+w has rank one.
  bool line(const U *space, int n, const Basis &inside, U w) {
    Matrix v = matrix(w);
    U b = 0, c = 0;
    for (Matrix x = v; x; x >>= 9) {
      U r = x & 511;
      if (r && !b)
        b = r;
      if (r && r != b)
        c = r;
    }
    assert(b && c);
    U rows[] = {b, c, b ^ c};
    for (U left : rows)
      for (U right : rows)
        if (left != right) {
          // For this ordered basis of the row space, take the component
          // along the first basis vector. Its mate gives the same coset.
          U first = 0;
          for (int i = 0; i < 9; i++) {
            U r = (v >> (9 * i)) & 511;
            if (r && r != right)
              first |= 1 << i;
          }
          Matrix a = outer(first, left);
          assert(one(a) && one(v ^ a));
          Basis test = inside;
          for (int i = 1; i < n; i++)
            if (one(a ^ matrix(space[i])))
              test.add(space[i]);
          if ((1 << test.rank) == n)
            return true;
        }
    return false;
  }
  int test(Basis b, int budget) {
    int slack = budget - b.rank;
    if (slack < 0)
      return 1;
    U space[512] = {};
    int n = 1;
    for (U v : b.pivot)
      if (v) {
        for (int i = 0; i < n; i++)
          space[i + n] = space[i] ^ v;
        n *= 2;
      }
    Basis low, inside;
    int pairs = 0;
    for (int i = 1; i < n; i++) {
      int r = rank(space[i]);
      if (r <= slack + 1)
        low.add(space[i]);
      if (r == 1)
        inside.add(space[i]);
      if (r == 2)
        pairs++;
    }
    if (low.rank < b.rank)
      return slack ? 3 : 2;
    if (inside.rank == b.rank || slack != 1)
      return 0;
    int needed = b.rank + 1 - inside.rank;
    if (2 * pairs < needed * (needed - 1))
      return 4;
    for (int i = 1; i < n; i++)
      if (rank(space[i]) == 2 && line(space, n, inside, space[i]))
        return 0;
    return 5;
  }
};
#ifndef COMPOSITION_WINDOW_LIBRARY
int main() {
  int k;
  if (!(std::cin >> k) || k < 2 || k > 9)
    return 1;
  U a[23][3];
  while (std::cin >> a[0][0]) {
    for (int i = 0; i < 23; i++)
      for (int j = 0; j < 3; j++)
        if ((i || j) && !(std::cin >> a[i][j]))
          return 2;
    Cut cuts[3];
    for (int m = 0; m < 3; m++)
      cuts[m].init(a, m);
    std::map<std::pair<int, int>, int> counts;
    for (U mask = (1u << k) - 1; mask < (1u << 23);) {
      Basis b[3];
      int best = 0;
      for (int j = 0; j < 3; j++) {
        b[j] = cuts[j].basis(mask);
        if (b[j].rank > b[best].rank)
          best = j;
        if (b[best].rank == k)
          break;
      }
      int reason = 0;
      for (int j = 0; j < 3 && !reason; j++) {
        int m = (best + j) % 3;
        reason = cuts[m].test(b[m], k - 1);
      }
      counts[{b[best].rank, reason}]++;
      if (!reason)
        std::cout << "open " << mask << "\n";
      U s = mask & -mask, t = mask + s;
      mask = t | (((mask ^ t) >> 2) / s);
    }
    for (auto &v : counts)
      std::cout << "count " << v.first.first << " " << v.first.second << " "
                << v.second << "\n";
    std::cout << "end\n" << std::flush;
  }
}
#endif
