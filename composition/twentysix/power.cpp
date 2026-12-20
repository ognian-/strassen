// Expand the shared coordinates of an entire frame only once.
#include <cassert>
#include <gmpxx.h>
#include <iostream>
using namespace std;
int main() {
  mpz_class a;
  while (cin >> a) {
    mpz_class x = 1, y = 0, p = a, q = 1, D = a * a - 1;
    for (unsigned long k = 16 * a.get_ui(); k; k >>= 1) {
      if (k & 1) {
        mpz_class xx = x * p + D * y * q;
        y = x * q + y * p;
        x = xx;
      }
      q = 2 * p * q;
      p = 2 * p * p - 1;
    }
    for (int rep = 0; rep < 2; rep++) {
      if (rep) {
        y = 2 * x * y;
        x = 2 * x * x - 1;
      }
      assert(x * x - D * y * y == 1);
      mpz_class r = y / (16 * a * a);
      assert(r * (16 * a * a) == y && (x - 1) % (4 * a) == 0);
      mpz_class sq = x * x, E = a + sq * (sq - a), d = (E - 1) / (4 * a),
                top = 2 * (E * E - a * a), c = top / x;
      assert(x * c == top && (4 * a) * d + 1 == E);
      for (const auto *v : {&c, &d, &r, &x})
        cout << mpz_sizeinbase(v->get_mpz_t(), 2) << " ";
    }
    cout << endl;
  }
}
