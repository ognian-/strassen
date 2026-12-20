#define XXIII_CHECK_SPAN
#include "../twentythree/replay.cpp"
// All same-leg sets of three among the seven proposed independent
// directions in the forced quotient. They occupy distinct products.
int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      std::cin >> u;
  U m, u, v[7];
  int side;
  while (std::cin >> m >> side >> u) {
    Tensor z;
    for (int i = 0; i < 23; i++)
      if (m >> i & 1)
        z.push_back(a[i]);
    z = project(z, side, u);
    Basis basis;
    for (U &x : v) {
      std::cin >> x;
      basis.add(x);
    }
    assert(basis.rank == 7);
    std::cout << m;
    for (int r = 0; r < 128; r++) {
      const int n = __builtin_popcount(r);
      if (n < 3 || n > 4)
        continue;
      int b = 13 - n;
      Tensor w = z;
      U y[7];
      std::copy(v, v + 7, y);
      for (int i = 0; i < 7; i++)
        if (r >> i & 1) {
          assert(y[i]);
          w = project(w, side, y[i]);
          for (int j = i + 1; j < 7; j++)
            if (y[j] & (y[i] & -y[i]))
              y[j] ^= y[i];
        }
      if (cover(w) <= b)
        continue;
      for (int k = 0; k < 3; k++) {
        Space s(w, k);
        if (s.rank() >= 7 && s.rank() + 3 >= b && rejects(s, b)) {
          std::cout << " " << r << " " << k;
          break;
        }
      }
    }
    std::cout << "\n";
  }
}
