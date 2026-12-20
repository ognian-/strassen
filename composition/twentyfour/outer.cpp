#include "../twentythree/forced.h"
// In the absence of a forced first projection use the entire active side.
// Every excluded direction has a forced second quotient and a failed inner
// span.
struct Outer {
  InnerSpan s;
  int i = 0, visited = 0, forced = 0;
  U dual = 0;
  std::vector<U> good, bad;
  bool fails(const Tensor &t) {
    auto pts = active(Space(t, 2));
    for (int j = 1; j < 3; ++j) {
      auto q = active(Space(t, (j + 2) % 3));
      if (q.size() < pts.size()) {
        pts = q;
        i = j;
      }
    }
    bool present[512] = {};
    for (auto a : t)
      present[a[i]] = true;
    std::stable_partition(pts.begin(), pts.end(),
                          [&](U x) { return present[x]; });
    Basis span;
    for (U v : pts) {
      if (!outside(span, v))
        continue;
      ++visited;
      Tensor q = project(t, i, v);
      bool rejected = false;
      if (cover(q) > 13) {
        auto d = directions(q);
        forced += !d.empty();
        for (auto [j, w] : d)
          if (s.fails(project(q, j, w))) {
            bad.insert(bad.end(), {v, U(j), w, U(s.failed), U(s.side)});
            rejected = true;
            break;
          }
      }
      if (!rejected) {
        span.add(v);
        good.push_back(v);
        if ((1u << span.rank) == pts.size() + 1)
          return false;
      }
    }
    for (U x = 1; x < 512; x++) {
      auto hit = [&](U u) { return __builtin_parity(x & u); };
      if (std::none_of(good.begin(), good.end(), hit) &&
          std::any_of(pts.begin(), pts.end(), hit)) {
        dual = x;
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
  U m;
  while (std::cin >> m) {
    Tensor t;
    for (int j = 0; j < 23; ++j)
      if (m >> j & 1)
        t.push_back(a[j]);
    assert(directions(t).empty());
    Outer x, c;
    bool why = x.fails(t);
    assert(!c.fails(plant(t)));
    std::cout << m << " " << why << " " << x.i << " " << x.dual << " "
              << x.visited << " " << x.forced << " " << x.s.pairs << " "
              << x.s.examined << " " << x.s.work.extensions << " " << c.visited
              << " " << x.good.size();
    for (U u : x.good)
      std::cout << " " << u;
    if (why)
      for (U u : x.bad)
        std::cout << " " << u;
    std::cout << "\n";
  }
}
