#include "branches.h"
// A forced first leg can be any direction coming from an internal product.
// Otherwise all first directions that admit a continuation must span.
// Repeat on a second leg. Never reject on quota exhaustion.
struct Search {
  Lower lower;
  int visits = 0, stops = 0, forced[2] = {}, spans[2] = {}, rejects = 0;
  bool fails(const Tensor &t, int d, int leg) {
    if (d == 2) {
      ++visits;
      bool bad = lower.fails(t);
      rejects += bad;
      return bad;
    }
    auto forces = directions(t);
    if (!forces.empty()) {
      ++forced[d];
      for (auto [i, u] : forces) {
        if (visits >= 192) {
          ++stops;
          break;
        }
        lower.address[d * 2] = i;
        lower.address[d * 2 + 1] = u;
        if (fails(project(t, i, u), d + 1, (i + 1) % 3))
          return true;
      }
      return false;
    }
    ++spans[d];
    auto pts = active(Space(t, (leg + 2) % 3));
    Basis ok;
    bool present[512] = {};
    for (auto a : t)
      present[a[leg]] = true;
    std::stable_partition(pts.begin(), pts.end(),
                          [&](U x) { return present[x]; });
    for (auto u : pts) {
      if (!outside(ok, u))
        continue;
      if (visits >= 192) {
        ++stops;
        return false;
      }
      lower.address[d * 2] = leg;
      lower.address[d * 2 + 1] = u;
      if (!fails(project(t, leg, u), d + 1, (leg + 1) % 3))
        ok.add(u);
      if ((1u << ok.rank) == pts.size() + 1)
        return false;
    }
    return (1u << ok.rank) != pts.size() + 1;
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
    for (int i = 0; i < 23; i++)
      if (m >> i & 1)
        t.push_back(a[i]);
    Search s, c;
    int leg = 0;
    for (int i = 1; i < 3; i++)
      if (Space(t, i).rank() < Space(t, leg).rank())
        leg = i;
    bool why = s.fails(t, 0, leg);
    assert(!c.fails(plant(t), 0, leg));
    std::cout << m << " " << why << " " << leg << " " << s.visits << " "
              << s.stops << " " << s.forced[0] << " " << s.forced[1] << " "
              << s.spans[0] << " " << s.spans[1] << " " << s.rejects;
    s.lower.report();
    std::cout << " " << c.visits << " " << c.rejects << "\n";
  }
}
