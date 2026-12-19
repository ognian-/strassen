// Rational-root sieve in primitive (b,c,d) coordinates of the five-mode kernel.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using I = int64_t;
using Wide = __int128_t;
using Mask = uint64_t;
constexpr int bound = 8192, width = (2 * bound + 64) / 64;
using Bits = array<Mask, width>;

// -det(Hessian)/(12 d) = A a^2 + B a + C.
Wide disc(I b, I c, I d) {
  I A = 8 * b * d + c * c + 14 * c * d + d * d;
  I B = -2 * b * b * c + 8 * b * b * d - 4 * b * c * c + 4 * b * c * d +
        64 * b * d * d - 6 * c * c * c - 8 * c * c * d + 170 * c * d * d -
        92 * d * d * d;
  I C = b * b * b * b + 4 * b * b * b * c + 12 * b * b * b * d +
        10 * b * b * c * c + 64 * b * b * c * d + 62 * b * b * d * d +
        12 * b * c * c * c + 76 * b * c * c * d - 64 * b * c * d * d -
        552 * b * d * d * d + 9 * c * c * c * c - 48 * c * c * c * d -
        542 * c * c * d * d - 904 * c * d * d * d + 541 * d * d * d * d;
  return Wide(B) * B - 4 * Wide(A) * C;
}

// For odd primes >3 the residual binary block must be three times
// the outer square of one vector, modulo every prime of good reduction.
bool passes(int b, int c, int d, int p, const vector<bool> &square) {
  if (!d)
    return true;
  int A = (8 * b * d + c * c + 14 * c * d + d * d) % p;
  if (!A)
    return true; // possible denominator in a
  int B = (-2 * b * b * c + 8 * b * b * d - 4 * b * c * c + 4 * b * c * d +
           64 * b * d * d - 6 * c * c * c - 8 * c * c * d + 170 * c * d * d -
           92 * d * d * d) %
          p;
  int C = (b * b * b * b + 4 * b * b * b * c + 12 * b * b * b * d +
           10 * b * b * c * c + 64 * b * b * c * d + 62 * b * b * d * d +
           12 * b * c * c * c + 76 * b * c * c * d - 64 * b * c * d * d -
           552 * b * d * d * d + 9 * c * c * c * c - 48 * c * c * c * d -
           542 * c * c * d * d - 904 * c * d * d * d + 541 * d * d * d * d) %
          p;
  for (int a = 0; a < p; a++)
    if ((A * a * a + B * a + C) % p == 0) {
      int x = -4 * a * b * d + 24 * a * d * d + 2 * b * b * c - 5 * b * b * d -
              12 * b * c * d - 44 * b * d * d + 336 * d * d * d;
      int y = 8 * a * d * d + 4 * b * c * d + 12 * b * d * d + 2 * c * c * c +
              15 * c * c * d + 36 * c * d * d + 27 * d * d * d;
      if (square[(3LL * d * x % p + p) % p] && square[3LL * d * y % p])
        return true;
    }
  return false;
}
struct Filter {
  int p;
  vector<Bits> rows;
  Filter(int m) : p(m), rows(p * p) {
    vector<bool> ok(p);
    for (int i = 0; i < p; i++)
      ok[i * i % p] = true;
    for (int c = 0; c < p; c++)
      for (int d = 0; d < p; d++) {
        vector<bool> allowed(p);
        for (int b = 0; b < p; b++)
          allowed[b] = passes(b, c, d, p, ok);
        for (int i = 0; i <= 2 * bound; i++)
          if (allowed[((i - bound) % p + p) % p])
            rows[c * p + d][i / 64] |= Mask(1) << (i % 64);
      }
  }
  const Bits &at(int c, int d) const {
    return rows[((c % p + p) % p) * p + d % p];
  }
};

int main(int argc, char **argv) {
  int M = argc > 1 ? std::stoi(argv[1]) : 4096;
  assert(M > 0 && M <= 4096);
  vector<Filter> filters;
  for (int p : {31, 29, 23, 19, 17, 13, 11, 7, 5})
    filters.emplace_back(p);
  I count = 0, squares = 0;
  for (int d = 1; d <= M; d++)
    for (int c = -M; c <= M; c++) {
      Bits line = filters[0].at(c, d);
      for (size_t h = 1; h < filters.size(); h++) {
        const auto &v = filters[h].at(c, d);
        for (int i = 0; i < width; i++)
          line[i] &= v[i];
      }
      for (int i = 0; i < width; i++)
        for (Mask m = line[i]; m; m &= m - 1) {
          int b = 64 * i + __builtin_ctzll(m) - bound;
          if (b < -2 * M || b > 2 * M)
            continue;
          ++count;
          Wide y = disc(b, c, d);
          if (y < 0)
            continue;
          I x = 0;
          for (I bit = I(1) << 49; bit; bit >>= 1)
            if (Wide(x + bit) * (x + bit) <= y)
              x += bit;
          if (Wide(x) * x != y)
            continue;
          ++squares;
          if (gcd(gcd(c, d), b) == 1)
            cout << b << " " << c << " " << d << " " << x << "\n";
        }
    }
  cout << M << " " << count << " " << squares << "\n";
}
