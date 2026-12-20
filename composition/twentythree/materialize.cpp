// Actually expand the e=5 lift and check the affected residuals.
#include <cassert>
#include <gmpxx.h>
#include <iostream>
using Z = mpz_class;
Z sq(const Z &x) { return x * x; }
int main() {
  Z a = 4060, u = 1, y = 0, b = a, v = 1, D = a * a - 1;
  int mul = 0;
  for (unsigned k = 64960; k; k >>= 1) {
    if (k & 1) {
      Z X = u * b + D * y * v, Y = u * v + y * b;
      u = X;
      y = Y;
      mul++;
    }
    if (k > 1) {
      Z X = b * b + D * v * v, Y = 2 * b * v;
      b = X;
      v = Y;
      mul++;
    }
  }
  Z x = 2 * a * a - 1, E = a + sq(u) * (sq(u) - a), d = (E - 1) / (4 * a),
    c = (2 * sq(E) - 1 - x) / u, r = y / (16 * a * a);
  assert(sq(x) == D * sq(2 * a) + 1);
  assert(sq(u) == 16 * sq(r) * sq(sq(2 * a)) * D + 1);
  assert((sq(E) - 1) * sq(2 + 8 * d * a) + 1 == sq(x + c * u));
  std::cout << mul;
  for (auto z : {c, d, r, u}) {
    assert(z > 0);
    std::cout << " " << mpz_sizeinbase(z.get_mpz_t(), 2);
    for (auto p : {1000000007, 1000000009, 998244353})
      std::cout << " " << z % p;
  }
  std::cout << "\n";
}
