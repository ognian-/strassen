#include "branches.h"
struct Scan {
  int high = 0, low = 0, direct = 0, other = 0;
  Lower check;
  bool fails(const Tensor &t) {
    std::set<Slices> seen;
    for (auto [i, u] : directions(t)) {
      auto p = project(t, i, u);
      for (auto [j, w] : directions(p)) {
        auto z = project(p, j, w);
        if (!seen.insert(slices(z)).second)
          continue;
        int r = 0;
        for (int k = 0; k < 3; k++)
          r = std::max(r, Space(z, k).rank());
        if (r == 9) {
          high++;
          continue;
        }
        low++;
        if (cover(z) <= 12) {
          direct++;
          continue;
        }
        other += r < 8;
        auto a = check.address;
        a[0] = i;
        a[1] = u;
        a[2] = j;
        a[3] = w;
        if (check.fails(z))
          return true;
      }
    }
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
    for (int i = 0; i < 23; i++)
      if (m >> i & 1)
        t.push_back(a[i]);
    Scan s, c;
    bool why = s.fails(t);
    assert(!c.fails(plant(t)));
    std::cout << m << " " << why << " " << s.high << " " << s.low << " "
              << s.direct << " " << s.other;
    s.check.report();
    std::cout << " " << c.low << " " << c.check.calls[2] << "\n";
  }
}
