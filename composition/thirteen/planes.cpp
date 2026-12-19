// Replay the no-internal, rank-eight stratum. Cache each second
// projection by its kernel before materializing the projected tensor.
#define XII_LIBRARY
#include "../twelve/project.cpp"

struct Replay {
  Results run;
  int same = 0, mixed = 0, distinct = 0, only = 0, steps = 0;
  std::map<std::array<U, 4>, bool> cache;
  bool next(const Tensor &t, U i, U u) {
    auto pass = [&](U j, U v) {
      std::array<U, 4> key;
      if (i == j) {
        assert(!(v & (u & -u)));
        same++;
        key = {i, j, std::min({u, v, u ^ v}), std::max({u, v, u ^ v})};
      } else {
        mixed++;
        key =
            i < j ? std::array<U, 4>{i, j, u, v} : std::array<U, 4>{j, i, v, u};
      }
      auto it = cache.find(key);
      if (it != cache.end())
        return it->second;
      distinct += i == j;
      ++only;
      return cache[key] = run.screen(project(t, j, v), 11);
    };
    Space s[3] = {{t, 0}, {t, 1}, {t, 2}};
    for (U k = 0; k < 3; k++)
      for (auto p : s[k].inside()) {
        auto [x, y] = factors(p);
        if (!pass((k + 1) % 3, x) || !pass((k + 2) % 3, y))
          return false;
      }
    for (U k = 0; k < 3; k++) {
      U j = (i + k) % 3;
      auto a = active(s[(j + 2) % 3]);
      Basis b;
      for (U v : a)
        if (outside(b, v)) {
          run.directions++;
          if (pass(j, v))
            b.add(v);
          if ((1u << b.rank) == 1 + a.size())
            break;
        }
      if ((1u << b.rank) != 1 + a.size())
        return false;
    }
    return true;
  }
  int test(const Tensor &t) {
    run.host = 0;
    for (U k = 0; k < 3; k++) {
      Space s(t, k);
      assert(s.inside().empty() && s.rank() <= 8);
      U i = (k + 1) % 3;
      auto a = active(s);
      Basis b;
      for (U u : a)
        if (outside(b, u)) {
          ++steps;
          // The budget-12 test is vacuous for ranks at most eight.
          if (next(project(t, i, u), i, u))
            b.add(u);
          if ((1u << b.rank) == 1 + a.size())
            break;
        }
      if ((1u << b.rank) != 1 + a.size())
        return 4;
    }
    return 0;
  }
};

int main() {
  Term a[23];
  for (auto &row : a)
    for (auto &v : row)
      if (!(std::cin >> v))
        return 1;
  U m;
  while (std::cin >> m) {
    Tensor t;
    for (int j = 0; j < 23; j++)
      if (m >> j & 1)
        t.push_back(a[j]);
    Replay r;
    auto p = probes, q = planes;
    int why = r.test(t);
    std::cout << m << " " << why << " " << r.steps << " " << r.run.directions
              << " " << probes - p << " " << planes - q << " " << r.same << " "
              << r.distinct << " " << r.mixed << " " << r.only - r.distinct
              << " " << r.run.cache.size() << std::endl;
  }
}
