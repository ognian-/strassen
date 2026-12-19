// Recover exactly the masks in the unrestricted rank-eight stratum of XII.
#define FAST_LIBRARY
#include "../eleven/fast.cpp"
int main() {
  Survey s;
  for (auto &a : s.a)
    for (auto &u : a)
      std::cin >> u;
  for (int k = 0; k < 3; k++)
    s.c[k].init(s.a, k);
  for (U m = (1 << 14) - 1; m < (1 << 23);) {
    int r = 0;
    for (int k = 0; k < 3 && r < 9; k++) {
      s.b[k] = s.c[k].basis(m);
      r = std::max(r, s.ranks[k] = s.b[k].rank);
    }
    if (r == 8) {
      bool good = true;
      for (int k = 0; k < 3; k++) {
        Probe q(s.c[k], s.b[k]);
        if (q.one_space.rank >= 3 && !s.quotient(q, m, 0, 13)) {
          good = false;
          break;
        }
      }
      if (good)
        std::cout << m << "\n";
    }
    U step = m & -m, t = m + step;
    m = t | (((m ^ t) >> 2) / step);
  }
}
