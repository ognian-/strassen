// Forced successive projections at budgets 14 and 13, then a slack-three test.
#define XIX_LIBRARY
#include "../eighteen/internal.cpp"
#define FAST_LIBRARY
#include "../eleven/fast.cpp"
using Direction = std::pair<int, U>;
std::set<Direction> directions(const Tensor &t) {
  std::set<Direction> d;
  for (int k = 0; k < 3; k++)
    for (auto p : Space(t, k).inside()) {
      auto [x, y] = factors(p);
      d.emplace((k + 1) % 3, x);
      d.emplace((k + 2) % 3, y);
    }
  return d;
}
#ifndef XXI_LIBRARY
#ifdef XX_LIBRARY
#include "../twenty/projection.h"
#else
struct Record {
  int trials = 0, low = 0, high = 0;
  long long incident[2] = {};
  int check(const Tensor &t) {
    for (auto [i, u] : directions(t)) {
      Tensor v = project(t, i, u);
      for (auto [j, w] : directions(v)) {
        Tensor z = project(v, j, w);
        ++trials;
        for (int k = 0; k < 3; k++) {
          Space s(z, k);
          if (s.rank() != 9)
            continue;
          Cut c;
          Basis b;
          c.cache.resize(512);
          for (int h = 0; h < 9; h++) {
            c.companion[h] = s.piv[h];
            b.add(1u << h);
          }
          Probe p(c, b);
          if (p.one_space.rank < 5) {
            low++;
            if (int r = reason(p))
              return r;
          } else if (p.one_space.rank == 5 || p.one_space.rank == 6) {
            high++;
            int r, l, e;
            long long before = incident[1];
            int result = diagnose(s, r, l, e, incident);
            // Cross-check every exclusion using a pruned representative
            // against the old extension test with the filter disabled.
            if (result == 6 && incident[1] > before)
              assert(diagnose(s, r, l, e) == result);
            if (result == 4 || result == 6 || result == 8)
              return result;
          }
        }
        if (trials >= 24)
          return 0;
      }
    }
    return 0;
  }
};
#endif
int main() {
  Survey control;
  for (auto &row : control.a)
    for (auto &u : row)
      std::cin >> u;
  for (int i = 0; i < 3; i++)
    control.c[i].init(control.a, i);
  U m;
  while (std::cin >> m) {
    assert(__builtin_popcount(m) == 15);
    Tensor t;
    for (int i = 0; i < 23; i++)
      if (m >> i & 1) {
        auto x = control.a[i];
        t.push_back({x[0], x[1], x[2]});
      }
    Record r;
    int why = r.check(t);
    // Drop the last product. Test this known cover in the first pass,
    // then split a term in the same fibre for the nested projections.
    U mask = m ^ (1u << (31 - __builtin_clz(m)));
    for (int i = 0; i < 3; i++) {
      control.b[i] = control.c[i].basis(mask);
      control.ranks[i] = control.b[i].rank;
    }
    for (int i = 0; i < 3; i++) {
      Probe p(control.c[i], control.b[i]);
      if (p.one_space.rank >= 3 && !control.quotient(p, mask, 0, 14))
        return 3;
    }
    t.pop_back();
    auto x = t.back();
    U y = x[0] == 1 ? 2 : 1;
    t.back()[0] ^= y;
    x[0] = y;
    t.push_back(x);
    Record plant;
    if (plant.check(t))
      return 2;
    std::cout << m << " " << why << " " << r.trials << " " << r.low << " "
              << r.high << " " << r.incident[0] << " " << r.incident[1] << " "
              << plant.trials << " " << plant.low << " " << plant.high;
#ifdef XX_LIBRARY
    r.extra();
    plant.extra();
#endif
    std::cout << "\n";
  }
}
#endif
