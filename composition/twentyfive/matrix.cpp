#include "../twentythree/forced.h"
// After one forced direction, project again on the same active leg.
// Both other legs can now still supply eight-dimensional cuts.
struct One {
  InnerSpan test;
  int i = -1;
  U u = 0, dual = 0;
  std::vector<U> good;
  bool fails(const Tensor &t, int leg, U dir) {
    i = leg;
    u = dir;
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

bool lower_pair(const Tensor &t, Direction d) {
  Tensor p = project(t, d.first, d.second);
  for (auto [j, w] : directions(p)) {
    Tensor q = project(p, j, w);
    if (cover(q) > 12 && Space(q, 0).rank() < 9 && Space(q, 1).rank() < 9 &&
        Space(q, 2).rank() < 9)
      return true;
  }
  return false;
}
int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      std::cin >> u;
  U m;
  int mode, n;
  while (std::cin >> m >> mode >> n) {
    Tensor t;
    for (int i = 0; i < 23; i++)
      if (m >> i & 1)
        t.push_back(a[i]);
    auto d = directions(t);
    int prior = -1;
    for (int w = 0; w < n; ++w) {
      U v;
      std::cin >> prior >> v;
      assert(d.erase({prior, v}));
    }
    std::vector<Direction> todo(d.begin(), d.end());
    if (mode == 9) {
      auto price = [&](Direction z) {
        return 2 * !lower_pair(t, z) + (z.first == prior);
      };
      if (!todo.empty()) {
        auto z = *std::min_element(
            todo.begin(), todo.end(),
            [&](Direction x, Direction y) { return price(x) < price(y); });
        todo = {z};
      }
    }
    Tensor p = plant(t);
    One c;
    auto choices = directions(p);
    if (!choices.empty())
      assert(!c.fails(p, choices.begin()->first, choices.begin()->second));
    std::cout << m << " " << d.size() << " " << c.test.pairs;
    for (auto [i, u] : todo) {
      One s;
      bool why = s.fails(t, i, u);
      std::cout << " " << why << " " << i << " " << u << " " << s.dual << " "
                << lower_pair(t, {i, u}) << " " << s.test.pairs << " "
                << s.test.examined << " " << s.test.work.extensions << " "
                << s.good.size();
      for (auto x : s.good)
        std::cout << " " << x;
      if (why)
        break;
    }
    std::cout << "\n";
  }
}
