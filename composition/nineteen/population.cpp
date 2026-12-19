// Count sorted flattening triples and test the forced internal basis at
// budget 14.
#define FAST_LIBRARY
#include "../eleven/fast.cpp"
#include <random>
struct Bin {
  int count = 0, rejected = 0;
  std::vector<U> live;
};
int main() {
  Survey s;
  for (auto &row : s.a)
    for (auto &x : row)
      std::cin >> x;
  for (int i = 0; i < 3; i++) {
    s.c[i].init(s.a, i);
    // The rank of masked coefficient rows equals their matrix-image
    // rank since even the entire companion list is independent.
    std::vector<Matrix> piv;
    for (auto x : s.c[i].companion) {
      auto y = reduce(x, piv);
      assert(y);
      piv.push_back(y);
      std::sort(piv.rbegin(), piv.rend());
    }
  }
  std::map<std::array<int, 3>, Bin> bins;
  for (U m = (1 << 15) - 1; m < (1 << 23);) {
    std::array<int, 3> ranks;
    for (int k = 0; k < 3; k++) {
      s.b[k] = s.c[k].basis(m);
      ranks[k] = s.ranks[k] = s.b[k].rank;
    }
    std::sort(ranks.begin(), ranks.end());
    auto &b = bins[ranks];
    b.count++;
    bool reject = false;
    for (int k = 0; k < 3 && !reject; k++) {
      Probe q(s.c[k], s.b[k]);
      if (q.one_space.rank >= 3 && !s.quotient(q, m, 0, 14))
        reject = true;
    }
    if (reject)
      b.rejected++;
    else
      b.live.push_back(m);
    U step = m & -m, t = m + step;
    m = t | (((m ^ t) >> 2) / step);
  }
  std::mt19937 rng(1901);
  for (auto &[r, b] : bins) {
    std::cout << r[0] << r[1] << r[2] << " " << b.count << " " << b.rejected;
    int cap = 64;
#ifdef DEEP_SAMPLE
    cap = r[2] == 8 ? b.live.size() : 128;
    auto saved = rng;
#endif
    for (int i = 0; i < cap && i < int(b.live.size()); i++) {
#ifdef DEEP_SAMPLE
      if (i == 64)
        saved = rng;
#endif
      std::swap(b.live[i], b.live[i + rng() % (b.live.size() - i)]);
      std::cout << " " << b.live[i];
    }
#ifdef DEEP_SAMPLE
    if (cap > 64 && b.live.size() > 64)
      rng = saved;
#endif
    std::cout << "\n";
  }
}
