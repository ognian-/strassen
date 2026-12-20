#include "../twentythree/forced.h"
// After one forced direction, project again on the same active leg.
// Both other legs can now still supply eight-dimensional cuts.
struct One {
  InnerSpan test;
  int i = -1;
  U u = 0, dual = 0;
  std::vector<U> good;
  bool fails(const Tensor &t, int mode) {
    auto d = directions(t);
    if (d.empty())
      return false;
    auto a = d.begin();
    if (mode == 1)
      while (a != d.end() && a->first == d.begin()->first)
        ++a;
    if (mode == 2) {
      // Prefer a first direction that exposes a nontrivial lower pair.
      for (; a != d.end(); ++a) {
        Tensor p = project(t, a->first, a->second);
        bool found = false;
        for (auto [j, w] : directions(p)) {
          Tensor q = project(p, j, w);
          if (cover(q) > 12 && Space(q, 0).rank() < 9 &&
              Space(q, 1).rank() < 9 && Space(q, 2).rank() < 9) {
            found = true;
            break;
          }
        }
        if (found)
          break;
      }
      if (a == d.end())
        return false;
    }
    assert(a != d.end());
    i = a->first;
    u = a->second;
    Tensor z = project(t, i, u);
    auto pts = active(Space(z, (i + 2) % 3));
    bool known[512] = {};
    for (auto a : z)
      known[a[i]] = true;
    std::stable_partition(pts.begin(), pts.end(),
                          [&](U x) { return known[x]; });
    Basis keep;
    for (U v : pts) {
      if (!outside(keep, v))
        continue;
      if (!test.fails(project(z, i, v))) {
        keep.add(v);
        good.push_back(v);
        if ((1u << keep.rank) == pts.size() + 1)
          return false;
      }
    }
    for (U v = 1; v < 512; v++) {
      bool hit = false;
      for (U x : good)
        if (__builtin_parity(v & x))
          hit = true;
      if (hit)
        continue;
      for (U x : pts)
        if (__builtin_parity(v & x)) {
          dual = v;
          return true;
        }
    }
    assert(pts.empty());
    return false;
  }
};
int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      std::cin >> u;
  U m, mode;
  while (std::cin >> m >> mode) {
    Tensor t;
    for (int i = 0; i < 23; i++)
      if (m >> i & 1)
        t.push_back(a[i]);
    One s, c;
    bool why = s.fails(t, mode);
    assert(!c.fails(plant(t), mode));
    std::cout << m << " " << why << " " << s.i << " " << s.u << " " << s.dual
              << " " << s.test.pairs << " " << s.test.examined << " "
              << s.test.work.extensions << " " << c.test.pairs;
    for (auto u : s.good)
      std::cout << " " << u;
    std::cout << "\n";
  }
}
