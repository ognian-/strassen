#include "forced.h"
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
    InnerSpan s, c;
    bool why = s.solve(t);
    assert(!c.solve(plant(t)));
    std::cout << m << " " << why << " " << s.pairs << " " << s.active << " "
              << s.inside << " " << s.examined << " " << s.work.extensions
              << " " << s.failed << " " << s.side;
    for (auto u : s.path)
      std::cout << " " << u;
    std::cout << " " << c.pairs << " " << c.examined << "\n";
  }
}
