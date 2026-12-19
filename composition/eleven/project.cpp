// Second pass. Memoize the entire projected binary tensor, including the
// budget.
#define PROJECT_LIBRARY
#include "../ten/project.cpp"
#define COVER_LIBRARY
#include "cover.cpp"

using Key = std::array<Matrix, 10>;
struct Results {
  std::map<Key, std::pair<int, bool>> cache;
  long long hits = 0, cross = 0, directions = 0;
  Workload log;
  int host;

  bool screen(const Tensor &t, int budget) {
    Key key = {};
    key[9] = budget;
    for (auto a : t)
      for (U v = a[0]; v; v &= v - 1)
        key[__builtin_ctz(v)] ^= outer(a[1], a[2]);
    auto it = cache.find(key);
    if (it != cache.end()) {
      hits++;
      cross += it->second.first != host;
      return it->second.second;
    }
    bool ans = check(t, budget);
    cache.emplace(key, std::make_pair(host, ans));
    return ans;
  }
  bool check(const Tensor &t, int budget) {
    if (budget < 10)
      return possible(t, budget, log);
    Space s[3] = {{t, 0}, {t, 1}, {t, 2}};
    for (auto &x : s)
      if (x.rank() + 2 >= budget)
        return possible(t, budget, log);
    for (auto &x : s)
      if (x.rank() + 3 == budget) {
        Cut c;
        c.cache.resize(1 << x.rank());
        Basis b;
        for (int i = 0; i < x.rank(); i++) {
          c.companion[i] = x.piv[i];
          b.add(1u << i);
        }
        Probe p(c, b);
        if (reason(p))
          return false;
      }
    if (budget == 10)
      return possible(t, budget, log);
    return true;
  }
  bool spans(const Tensor &t, int budget, const Space &s, int i) {
    auto a = active(s);
    Basis b;
    for (U v : a) {
      if (!outside(b, v))
        continue;
      directions++;
      if (screen(project(t, (i + 1) % 3, v), budget - 1)) {
        b.add(v);
        if ((1u << b.rank) == a.size() + 1)
          return true;
      }
    }
    return a.empty();
  }
  bool deeper(const Tensor &t, int leg) {
    Space s[3] = {{t, 0}, {t, 1}, {t, 2}};
    for (int i = 0; i < 3; i++)
      for (Matrix v : s[i].inside()) {
        auto [x, y] = factors(v);
        if (!screen(project(t, (i + 1) % 3, x), 10) ||
            !screen(project(t, (i + 2) % 3, y), 10))
          return false;
      }
    // Project on the same active leg again, then try the other legs.
    for (int j = 0; j < 3; j++) {
      int i = (leg + j) % 3;
      if (!spans(t, 11, s[i], i))
        return false;
    }
    return true;
  }
  int classify(const Tensor &t, int &inside) {
    Space s[3] = {{t, 0}, {t, 1}, {t, 2}};
    std::vector<Matrix> pts[3];
    for (int i = 0; i < 3; i++) {
      pts[i] = s[i].inside();
      inside += pts[i].size();
    }
    for (int i = 0; i < 3; i++)
      for (Matrix v : pts[i]) {
        auto [x, y] = factors(v);
        if (!screen(project(t, (i + 1) % 3, x), 11) ||
            !screen(project(t, (i + 2) % 3, y), 11))
          return 1;
      }
    // Two distinct internal products in the same cut are independent.
    for (int i = 0; i < 3; i++)
      for (Matrix v : pts[i])
        for (Matrix w : pts[i])
          if (w != v) {
            auto [x, y] = factors(v);
            auto [a, b] = factors(w);
            if (!screen(project(project(t, (i + 1) % 3, x), (i + 2) % 3, b),
                        10))
              return 2;
          }
    for (int i = 0; i < 3; i++)
      if (!spans(t, 12, s[i], i))
        return 3;
    for (int i = 0; i < 3; i++)
      for (Matrix v : pts[i]) {
        auto [x, y] = factors(v);
        if (!deeper(project(t, (i + 1) % 3, x), i) ||
            !deeper(project(t, (i + 2) % 3, y), (i + 1) % 3))
          return 4;
      }
    for (int i = 0; i < 3; i++) {
      auto a = active(s[i]);
      Basis b;
      for (U v : a) {
        if (!outside(b, v))
          continue;
        directions++;
        auto u = project(t, (i + 1) % 3, v);
        if (screen(u, 11) && deeper(u, i))
          b.add(v);
        if ((1u << b.rank) == a.size() + 1)
          break;
      }
      if ((1u << b.rank) < a.size() + 1)
        return 5;
    }
    return 0;
  }
};
#ifndef XI_PROJECT_LIBRARY
int main() {
  Results run;
  int count;
  while (std::cin >> run.host >> count) {
    Term a[23];
    for (auto &row : a)
      for (auto &v : row)
        std::cin >> v;
    while (count--) {
      U mask;
      std::cin >> mask;
      Tensor t;
      for (int i = 0; i < 23; i++)
        if (mask >> i & 1)
          t.push_back(a[i]);
      int inside = 0;
      auto before = run.directions;
      int v = run.classify(t, inside);
      std::cout << run.host << " " << mask << " " << inside << " " << v << " "
                << run.directions - before << std::endl;
    }
  }
  std::cout << "stats " << run.cache.size() << " " << run.hits << " "
            << run.cross << " " << run.log.fano << " " << run.directions << " "
            << probes << " " << planes << std::endl;
}
#endif
