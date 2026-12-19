// Sweep the largest-rank-nine windows. Use the same cheap tests as XII
// before projecting forced internal factors.
#define FAST_LIBRARY
#include "../eleven/fast.cpp"
#include <tuple>

struct Fast : Survey {
  long long singles = 0, hard = 0;
  bool screen(U mask, int leg, U v) {
    // When the projected leg drops to eight, check every other
    // nine-dimensional cut. Skip cuts with lower rank.
    for (int d = 1; d <= 2; d++) {
      int j = (leg + d) % 3;
      if (ranks[j] != 9)
        continue;
      Cut cut;
      Matrix row[9] = {};
      for (U h = mask; h; h &= h - 1) {
        U *p = a[__builtin_ctz(h)];
        U y = p[leg];
        if (y & (v & -v))
          y ^= v;
        Matrix z = outer(y, p[3 - leg - j]);
        for (U w = p[j]; w; w &= w - 1)
          row[__builtin_ctz(w)] ^= z;
      }
      Basis id;
      std::vector<Matrix> piv;
      for (Matrix z : row) {
        z = reduce(z, piv);
        if (!z)
          break;
        cut.companion[piv.size()] = z;
        id.add(1u << piv.size());
        piv.push_back(z);
        std::sort(piv.rbegin(), piv.rend());
      }
      if (piv.size() != 9)
        continue;
      singles++;
      cut.cache.resize(512);
      Probe q(cut, id);
      if (q.two_space.rank < 5)
        return false;
      hard++;
      if (reason(q))
        return false;
    }
    return true;
  }
  int process9(U m) {
    int r = 0;
    for (int i = 0; i < 3; i++) {
      b[i] = c[i].basis(m);
      r = std::max(r, ranks[i] = b[i].rank);
    }
    if (r != 9)
      return -1;
    std::vector<std::pair<int, U>> forced;
    for (int i = 0; i < 3; i++) {
      Probe q(c[i], b[i]);
      if (q.one_space.rank >= 2 && !quotient(q, m, 0, 13))
        return 1;
      if (q.one_space.rank) {
        // A pivot is a sum of internal matrices. Extract an actual
        // internal point below, not the pivot itself.
        int n = 1;
        U basis[512] = {};
        for (U v : q.one_space.pivot)
          if (v) {
            for (int k = 0; k < n; k++) {
              U x = basis[n + k] = basis[k] ^ v;
              if (q.c.rank(x) != 1)
                continue;
              Matrix M = q.c.matrix(x);
              U left = 0, right = 0;
              for (int j = 0; M; M >>= 9, j++)
                if (M & 511) {
                  left |= 1u << j;
                  right = M & 511;
                }
              forced.emplace_back((i + 1) % 3, left);
              forced.emplace_back((i + 2) % 3, right);
            }
            n *= 2;
          }
      }
    }
    if (forced.empty())
      return 0;
    // Select factors on smaller legs first.
    std::stable_sort(forced.begin(), forced.end(), [&](auto x, auto y) {
      return ranks[x.first] < ranks[y.first];
    });
    for (auto [i, v] : forced)
      if (!screen(m, i, v))
        return 2;
    return 3;
  }
};
#ifndef XIII_SWEEP_LIBRARY
int main(int argc, char **argv) {
  Fast s;
  for (auto &t : s.a)
    for (auto &x : t)
      if (!(std::cin >> x))
        return 1;
  for (int j = 0; j < 3; j++)
    s.c[j].init(s.a, j);
  int limit = argc > 1 ? std::stoi(argv[1]) : 817190;
  int counts[5] = {}, n = 0;
  for (U m = (1 << 14) - 1; m < (1 << 23) && n < limit;) {
    int why = s.process9(m);
    counts[why + 1]++;
    if (why == 0 || why == 3)
      std::cout << why << " " << m << "\n";
    if (++n % 20000 == 0)
      std::cout.flush();
    U bit = m & -m, t = m + bit;
    m = t | (((m ^ t) >> 2) / bit);
  }
  std::cout << "stats";
  for (int x : counts)
    std::cout << " " << x;
  std::cout << " " << s.tests << " " << s.singles << " " << s.hard << " "
            << probes << " " << planes << std::endl;
}
#endif
