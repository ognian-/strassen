// Exhaust one extra checkpoint up to rotation and reversal. Every repeated
// window is permitted. An uncovered binary column excludes an integral lift.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
using namespace std;

using Bits = array<uint64_t, 7>;
namespace {
Bits hits[16384];
int row[16384][429];
} // namespace
int main() {
  int p, n, d;
  cin >> p >> d;
  n = 2 * p;
  assert(p <= 7 && d <= 429);
  Bits all{};
  for (int j = 0; j < d; j++)
    all[j / 64] |= 1ull << (j % 64);
  int a;
  while (cin >> a) {
    for (int j = 0; j < d; j++) {
      int x;
      cin >> x;
      assert(cin);
      row[a][j] = abs(x);
      if (x % 2)
        hits[a][j / 64] |= 1ull << (j % 64);
    }
  }
  int perm[14], w[7];
  iota(perm, perm + n, 0);
  uint64_t seen = 0, binary = 0, gcd1 = 0, unit = 0;
  int best[8];
  fill_n(best, 8, 1000);
  string book[8];
  do {
    if (perm[1] > perm[n - 1])
      continue;
    seen++;
    w[0] = 0;
    for (int j = 0; j < p; j++)
      w[0] |= 1 << perm[j];
    auto header = hits[w[0]][0];
    for (int i = 1; i < p; i++) {
      w[i] = w[i - 1] ^ (1 << perm[i - 1]) ^ (1 << perm[p + i - 1]);
      header |= hits[w[i]][0];
    }
    if (header != all[0])
      continue;
    Bits b = hits[w[0]];
    for (int j = 1; j < 7; j++)
      for (int i = 1; i < p; i++)
        b[j] |= hits[w[i]][j];
    b[0] = header;
    if (b != all)
      continue;
    binary++;
    bool ok = true;
    for (int j = 0; j < d && ok; j++) {
      int g = 0;
      for (int i = 0; i < p; i++)
        g = gcd(g, row[w[i]][j]);
      if (g != 1)
        ok = false;
    }
    if (!ok)
      continue;
    gcd1++;
    bool one = true;
    for (int j = 0; j < d && one; j++) {
      bool good = false;
      for (int k = 0; k < p; k++)
        good |= row[w[k]][j] == 1;
      one &= good;
    }
    unit += one;
    int fee = p;
    for (int mask = 1; mask < (1 << p) - 1; mask++) {
      int r = popcount(unsigned(mask));
      if (r >= fee)
        continue;
      bool useful = true;
      for (int j = 0; j < d && useful; j++) {
        int g = 0;
        for (int i = 0; i < p; i++)
          if (mask >> i & 1)
            g = gcd(g, row[w[i]][j]);
        if (g != 1)
          useful = false;
      }
      if (useful)
        fee = r;
    }
    // Labels numbered in the last order. Return the cheapest representative.
    for (int start = 0; start < n; start++)
      for (int dir : {-1, 1}) {
        int inversions = 0;
        string q;
        for (int i = 0; i < n; i++) {
          int u = perm[(start + i * dir + n) % n];
          q += "0123456789abcd"[u];
          for (int j = 0; j < i; j++)
            inversions += perm[(start + j * dir + n) % n] > u;
        }
        for (int h = fee; h <= p; h++)
          if (inversions < best[h]) {
            best[h] = inversions;
            book[h] = q;
          }
      }
  } while (next_permutation(perm + 1, perm + n));
  cout << seen << " " << binary << " " << gcd1 << " " << unit << "\n";
  for (int i = 1; i <= p; i++)
    if (!book[i].empty())
      cout << i << " " << best[i] << " " << book[i] << "\n";
}
