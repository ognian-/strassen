#define XXIII_CHECK_SPAN
#include "replay.cpp"

// Check the outer annihilator. For every outside direction find an inner
// obstruction from scratch by scanning both sides, with no plane index.
int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      std::cin >> u;
  U m, u, dual;
  int leg, n;
  while (std::cin >> m >> leg >> u >> dual >> n) {
    Tensor t;
    for (int j = 0; j < 23; ++j)
      if (m >> j & 1)
        t.push_back(a[j]);
    assert(directions(t).count({leg, u}));
    Tensor z = project(t, leg, u);
    auto pts = active(Space(z, (leg + 2) % 3));
    Basis keep;
    for (int j = 0; j < n; ++j) {
      U w;
      std::cin >> w;
      assert(std::find(pts.begin(), pts.end(), w) != pts.end() &&
             !__builtin_parity(w & dual));
      keep.add(w);
    }
    assert(keep.rank == n && ((1u << n) == pts.size() + 1) == !dual);
    int branches = 0, trials = 0, hit = 0;
    for (U v : pts)
      if (__builtin_parity(v & dual)) {
        ++hit;
        Tensor p = project(z, leg, v);
        assert(cover(p) > 12);
        bool found = false;
        for (int k = 0; k < 3 && !found; ++k) {
          if (Space(p, k).rank() != 8)
            continue;
          for (int h = 0; h < 3 && !found; ++h)
            if (h != k) {
              auto vec = active(Space(p, (h + 2) % 3));
              Basis ok;
              for (U w : vec) {
                if (!outside(ok, w))
                  continue;
                ++trials;
                Space s(project(p, h, w), k);
                if (s.rank() < 8 || !rejects(s, 11))
                  ok.add(w);
                if ((1u << ok.rank) == vec.size() + 1)
                  break;
              }
              found = (1u << ok.rank) < vec.size() + 1;
            }
        }
        assert(found);
        ++branches;
      }
    assert(dual ? 2 * hit == int(pts.size() + 1) : !hit);
    std::cout << m << " " << pts.size() << " " << hit << " " << branches << " "
              << trials << "\n";
  }
}
