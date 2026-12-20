#define XXIII_CHECK_SPAN
#include "../twentythree/replay.cpp"
int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      std::cin >> u;
  U m, x, y, u;
  int i, j, h, k;
  while (std::cin >> m >> i >> u >> x >> j >> y >> k >> h) {
    Tensor t;
    for (int z = 0; z < 23; z++)
      if (m >> z & 1)
        t.push_back(a[z]);
    if (i == j || j < 0) {
      assert(directions(t).count({i, u}));
      t = project(t, i, u);
      if (j >= 0 && (y & (x & -x)))
        y ^= x;
    }
    t = project(t, i, x);
    if (j >= 0)
      t = project(t, j, y);
    if (i == j) {
      if (h == 10) {
        U w;
        int l;
        std::cin >> l >> w;
        assert(directions(t).count({l, w}));
        t = project(t, l, w);
      }
      assert(rejects(Space(t, k), h));
      std::cout << m << " " << i << " " << j << " " << h << "\n";
    } else {
      assert(cover(t) > 12 && Space(t, k).rank() == 8);
      auto vs = active(Space(t, (h + 2) % 3));
      Basis ok;
      for (auto z : vs) {
        Space s(project(t, h, z), k);
        if (s.rank() < 8 || !rejects(s, 11))
          ok.add(z);
      }
      assert((1u << ok.rank) < vs.size() + 1);
      std::cout << m << " " << i << " " << j << " " << vs.size() << "\n";
    }
  }
}
