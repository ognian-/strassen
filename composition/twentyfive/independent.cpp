#define XXIII_CHECK_SPAN
#include "../twentythree/replay.cpp"
// Recheck failed outer spans with a forced second quotient chosen separately
// at each outside direction. No projection index used by this verifier.
int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      std::cin >> u;
  U m, d;
  int i, n;
  while (std::cin >> m >> i >> d >> n) {
    Tensor t;
    for (int j = 0; j < 23; ++j)
      if (m >> j & 1)
        t.push_back(a[j]);
    assert(directions(t).empty());
    auto pts = active(Space(t, (i + 2) % 3));
    Basis good;
    for (int j = 0; j < n; ++j) {
      U x;
      std::cin >> x;
      assert(std::find(pts.begin(), pts.end(), x) != pts.end() &&
             !__builtin_parity(x & d));
      good.add(x);
    }
    assert(good.rank == n && ((1u << n) == pts.size() + 1) == !d);
    std::cin >> n;
    std::set<U> done;
    int trials = 0;
    for (int r = 0; r < n; ++r) {
      U v, w;
      int j, k, h;
      std::cin >> v >> j >> w >> k >> h;
      if (!__builtin_parity(v & d))
        continue;
      assert(done.insert(v).second);
      auto p = project(t, i, v);
      assert(directions(p).count({j, w}));
      auto y = project(p, j, w);
      assert(cover(y) > 12 && Space(y, k).rank() == 8);
      auto vec = active(Space(y, (h + 2) % 3));
      Basis ok;
      for (U z : vec) {
        ++trials;
        Space s(project(y, h, z), k);
        if (s.rank() < 8 || !rejects(s, 11))
          ok.add(z);
      }
      assert((1u << ok.rank) < vec.size() + 1);
    }
    for (U x : pts)
      if (__builtin_parity(x & d))
        assert(done.count(x));
    assert(!d || done.size() * 2 == pts.size() + 1);
    std::cout << m << " " << i << " " << pts.size() << " " << done.size() << " "
              << trials << "\n";
  }
}
