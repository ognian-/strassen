#include "branches.h"
// No plane index, side filtering, cache or early candidate ordering.
// Redo a reported failure from its labelled projections.
bool rejects(const Space &s, int budget) {
  int r = s.rank();
  assert(r >= 7 && r <= 9 && r < budget && r >= budget - 3);
  Cut c;
  Basis b;
  Work w;
  c.cache.resize(1 << r);
  for (int j = 0; j < r; j++) {
    b.add(1u << j);
    c.companion[j] = s.piv[j];
  }
  if (r + 3 == budget) {
    Probe p(c, b);
    return reason(p);
  }
  return test(c, b, w, budget);
}
#ifndef XXIII_CHECK_SPAN
int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      std::cin >> u;
  U m;
  int i, b, h;
  while (std::cin >> m >> i >> b >> h) {
    Tensor t;
    for (int j = 0; j < 23; j++)
      if (m >> j & 1)
        t.push_back(a[j]);
    int d = h < 0 ? 14 - b : 2;
    for (int j = 0; j < d; j++) {
      int k;
      U v;
      std::cin >> k >> v;
      assert(directions(t).count({k, v}));
      t = project(t, k, v);
    }
    assert(cover(t) > 14 - d);
    if (h < 0) {
      assert(rejects(Space(t, i), b));
      std::cout << m << " " << d << " " << i << " " << Space(t, i).rank()
                << "\n";
      continue;
    }
    assert(Space(t, i).rank() == 8);
    auto pts = active(Space(t, (h + 2) % 3));
    Basis ok;
    int drop = 0, passed = 0;
    for (auto u : pts) {
      Space s(project(t, h, u), i);
      if (s.rank() < 8) {
        drop++;
        ok.add(u);
        continue;
      }
      if (!rejects(s, 11)) {
        ok.add(u);
        passed++;
      }
    }
    assert((1u << ok.rank) < pts.size() + 1);
    U dual = 0;
    int checked = 0;
    for (U v = 1; v < 512; v++) {
      bool hit = false;
      for (U u : ok.pivot)
        if (__builtin_parity(v & u))
          hit = true;
      if (hit)
        continue;
      for (auto u : pts)
        if (__builtin_parity(v & u))
          checked++;
      if (checked) {
        dual = v;
        break;
      }
    }
    assert(dual && 2 * checked == int(pts.size() + 1));
    std::cout << m << " 2 " << i << " " << h << " " << pts.size() << " " << drop
              << " " << passed << " " << ok.rank << " " << dual << "\n";
  }
}
#endif
