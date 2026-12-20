#include "branches.h"
// An internal product after the first two projections is not a reason to stop.
// When projecting v drops the rank, accept v. Test all other directions.
struct InnerSpan {
  long long pairs = 0, active = 0, inside = 0, examined = 0;
  Totals work;
  U path[4] = {};
  int failed = -1, side = -1;
  bool fails(const Tensor &t) {
    ++pairs;
    if (cover(t) <= 12)
      return false;
    for (int k = 0; k < 3; k++) {
      Space s(t, k);
      if (s.rank() != 8)
        continue;
      ++active;
      for (bool flip : {false, true}) {
        Index ix(s, flip);
        if (ix.ones.rank >= 4)
          break;
        if (!flip && ix.ones.rank)
          ++inside;
        int leg = (k + (flip ? 2 : 1)) % 3;
        auto pts = ::active(Space(t, (leg + 2) % 3));
        Basis ok;
        bool presented[512] = {};
        for (auto a : t)
          presented[a[leg]] = true;
        std::stable_partition(pts.begin(), pts.end(),
                              [&](U u) { return presented[u]; });
        for (U u : pts) {
          if (!outside(ok, u))
            continue;
          ++examined;
          if (ix.allows(u, work))
            ok.add(u);
          if ((1u << ok.rank) == pts.size() + 1)
            break;
        }
        if ((1u << ok.rank) != pts.size() + 1) {
          failed = k;
          side = leg;
          return true;
        }
      }
    }
    return false;
  }
  bool solve(const Tensor &t) {
    std::set<Slices> seen;
    for (auto [i, u] : directions(t)) {
      Tensor v = project(t, i, u);
      for (auto [j, w] : directions(v)) {
        Tensor z = project(v, j, w);
        if (!seen.insert(slices(z)).second)
          continue;
        if (fails(z)) {
          path[0] = i;
          path[1] = u;
          path[2] = j;
          path[3] = w;
          return true;
        }
      }
    }
    return false;
  }
};
