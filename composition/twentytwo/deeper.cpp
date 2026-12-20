// Distinct three-step projections that retain a rank-nine cut.
#define XXI_LIBRARY
#include "../nineteen/matrix.cpp"
#include <iostream>

using TripleKey = std::array<Matrix, 9>;
TripleKey slices(const Tensor &t) {
  TripleKey a = {};
  for (auto term : t)
    for (U v = term[0]; v; v &= v - 1)
      a[__builtin_ctz(v)] ^= outer(term[1], term[2]);
  return a;
}
struct Record {
  int pairs = 0, triples = 0, cuts = 0;
  std::array<U, 7> path = {};
  int check(const Tensor &t) {
    std::set<TripleKey> seen, seen3;
    for (auto [i, u] : directions(t)) {
      auto v = project(t, i, u);
      for (auto [j, w] : directions(v)) {
        auto z = project(v, j, w);
        if (!seen.insert(slices(z)).second)
          continue;
        ++pairs;
        bool possible = false;
        for (int a = 0; a < 3; a++)
          possible |= Space(z, a).rank() == 9;
        if (!possible)
          continue;
        for (auto [k, x] : directions(z)) {
          auto y = project(z, k, x);
          if (!seen3.insert(slices(y)).second)
            continue;
          ++triples;
          for (int a = 0; a < 3; a++) {
            Space s(y, a);
            if (s.rank() != 9)
              continue;
            ++cuts;
            path = {U(i), u, U(j), w, U(k), x, U(a)};
            Cut c;
            Basis b;
            Work work;
            c.cache.resize(512);
            for (int h = 0; h < 9; h++) {
              c.companion[h] = s.piv[h];
              b.add(1u << h);
            }
            if (int code = test(c, b, work, 11))
              return code;
          }
        }
      }
    }
    return 0;
  }
};
int main() {
  Survey control;
  for (auto &row : control.a)
    for (auto &u : row)
      std::cin >> u;
  U m;
  while (std::cin >> m) {
    Tensor t;
    for (int i = 0; i < 23; i++)
      if (m >> i & 1) {
        auto x = control.a[i];
        t.push_back({x[0], x[1], x[2]});
      }
    Record r, plant;
    int code = r.check(t);
    t.pop_back();
    auto x = t.back();
    U y = x[0] == 1 ? 2 : 1;
    t.back()[0] ^= y;
    x[0] = y;
    t.push_back(x);
    assert(!plant.check(t));
    std::cout << m << " " << code << " " << r.pairs << " " << r.triples << " "
              << r.cuts << " " << plant.cuts;
    for (auto x : r.path)
      std::cout << " " << x;
    std::cout << "\n";
  }
}
