// Cost of exactly one additional projection. Apply the same-direction
// spanning test first, with no third direction or budget-ten search.
#define XI_PROJECT_LIBRARY
#include "../eleven/project.cpp"
struct Two {
  Results run;
  int first = 0, second = 0, tried = 0;
  Two() { run.host = 0; }
  bool next(const Tensor &t, int leg) {
    ++second;
    // Use each internal point on the projected tensor.
    Space s[3] = {{t, 0}, {t, 1}, {t, 2}};
    for (int k = 0; k < 3; k++) {
      for (auto p : s[k].inside()) {
        auto [x, y] = factors(p);
        if (!run.screen(project(t, (k + 1) % 3, x), 11) ||
            !run.screen(project(t, (k + 2) % 3, y), 11))
          return false;
      }
    }
    for (int k = 0; k < 3; k++) {
      int i = (leg + 2 + k) % 3;
      if (!run.spans(t, 12, s[i], i))
        return false;
    }
    return true;
  }
  int test(const Tensor &t, int &inside) {
    Space s[3] = {{t, 0}, {t, 1}, {t, 2}};
    std::vector<std::pair<int, U>> forced;
    for (int k = 0; k < 3; k++)
      for (auto p : s[k].inside()) {
        auto [x, y] = factors(p);
        inside++;
        forced.emplace_back((k + 1) % 3, x);
        forced.emplace_back((k + 2) % 3, y);
      }
    for (auto [i, u] : forced) {
      ++first;
      if (!run.screen(project(t, i, u), 12))
        return 1;
    }
    // Price the single-direction test in isolation, including the
    // unforced case. Cached results can also be used in the next round.
    for (int k = 0; k < 3; k++) {
      auto a = active(s[k]);
      Basis b;
      for (U v : a)
        if (outside(b, v)) {
          ++first;
          if (run.screen(project(t, (k + 1) % 3, v), 12))
            b.add(v);
          if ((1u << b.rank) == 1 + a.size())
            break;
        }
      if ((1u << b.rank) < 1 + a.size())
        return 3;
    }
    for (auto [i, u] : forced)
      if (!next(project(t, i, u), i))
        return 2;
    for (int k = 0; k < 3; k++) {
      auto a = active(s[k]);
      Basis b;
      for (U v : a)
        if (outside(b, v)) {
          ++tried;
          int i = (k + 1) % 3;
          auto z = project(t, i, v);
          if (run.screen(z, 12) && next(z, i))
            b.add(v);
          if ((1u << b.rank) == 1 + a.size())
            break;
        }
      if ((1u << b.rank) < 1 + a.size())
        return 4;
    }
    return 0;
  }
};
#ifndef XII_LIBRARY
int main() {
  Term a[23];
  for (auto &row : a)
    for (auto &v : row)
      if (!(std::cin >> v))
        return 1;
  U m;
  while (std::cin >> m) {
    assert(__builtin_popcount(m) == 14);
    Tensor t;
    for (int j = 0; j < 23; j++)
      if (m >> j & 1)
        t.push_back(a[j]);
    Two f;
    int inside = 0;
    auto p = probes, q = planes;
    int reason = f.test(t, inside);
    std::cout << m << " " << inside << " " << reason << " " << f.first << " "
              << f.second << " " << f.run.directions << " " << probes - p << " "
              << planes - q << " " << f.tried << std::endl;
  }
}
#endif
