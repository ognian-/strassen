// Two simultaneous factor bases, or two directions after forced projection.
#include "../twentythree/forced.h"
// branches.h has no inclusion guard. Reuse its Lower test at depth one.
int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      std::cin >> u;
  U m;
  int first;
  while (std::cin >> m >> first) {
    Tensor t;
    for (int j = 0; j < 23; ++j)
      if (m >> j & 1)
        t.push_back(a[j]);
    U v;
    std::cin >> v;
    if (first >= 0) {
      assert(directions(t).count({first, v}));
      t = project(t, first, v);
    }
    int k = first < 0 ? 3 : 1;
    std::vector<U> bases[3];
    for (int d = 0; d < k; d++) {
      int i = first < 0 ? d : first, n;
      std::cin >> n;
      Basis b;
      auto pts = active(Space(t, (i + 2) % 3));
      while (n--) {
        U w;
        std::cin >> w;
        b.add(w);
        bases[i].push_back(w);
        assert(std::find(pts.begin(), pts.end(), w) != pts.end());
      }
      assert(b.rank == bases[i].size() && (1U << b.rank) == pts.size() + 1);
    }
    InnerSpan s;
    int total = 0, shortcuts = 0, plantchecks = 0;
    std::vector<int> failures;
    if (first < 0) {
      for (int i = 0; i < 3; i++)
        for (int j = i + 1; j < 3; j++)
          for (U x : bases[i])
            for (U y : bases[j]) {
              auto dz = project(project(t, i, x), j, y);
              ++total;
              if (cover(dz) <= 12) {
                ++shortcuts;
                continue;
              }
              if (s.fails(dz))
                failures.insert(failures.end(),
                                {i, int(x), j, int(y), s.failed, s.side});
            }
      Tensor pt = plant(t);
      for (int j = 1; j <= 2; ++j) {
        auto dt = project(project(pt, 0, pt[0][0]), j, pt[1][j]);
        assert(!s.fails(dt));
        ++plantchecks;
      }
    } else {
      auto &b = bases[first];
      for (size_t l = 0; l < b.size(); l++)
        for (size_t r = l + 1; r < b.size(); r++) {
          auto q = project(t, first, b[l]);
          U w = b[r] ^ ((b[r] & (b[l] & -b[l])) ? b[l] : 0);
          auto dz = project(q, first, w);
          ++total;
          if (cover(dz) <= 11) {
            ++shortcuts;
            continue;
          }
          Lower low;
          if (low.fails(dz, 1))
            failures.insert(failures.end(),
                            {int(b[l]), int(b[r]), low.leg, low.budget,
                             int(low.address[6]), int(low.address[7])});
        }
      // First successful second direction. Keep an independent span
      // in the double quotient, checking every outside point as needed.
      auto q = project(t, first, b[0]);
      auto pts = active(Space(q, (first + 2) % 3));
      Basis kept;
      std::vector<U> good, bad;
      for (auto w : pts)
        if (outside(kept, w)) {
          Lower low;
          if (low.fails(project(q, first, w), 1))
            bad.push_back(w);
          else {
            kept.add(w);
            good.push_back(w);
          }
          if ((1U << kept.rank) == pts.size() + 1)
            break;
        }
      std::cout << m << " " << first << " " << v << " " << b[0] << " "
                << pts.size() << " " << good.size() << " " << bad.size();
      for (auto w : good)
        std::cout << " " << w;
      for (auto w : bad)
        std::cout << " " << w;
      std::cout << " ";
    }
    if (first < 0)
      std::cout << m << " ";
    std::cout << total << " " << shortcuts << " " << plantchecks << " "
              << failures.size() / 6;
    for (auto x : failures)
      std::cout << " " << x;
    std::cout << "\n";
  }
}
