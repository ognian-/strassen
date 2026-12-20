// Add one new factor, retaining the old component constraints.
#include "../twentythree/forced.h"
int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      std::cin >> u;
  U m;
  int first;
  while (std::cin >> m >> first) {
    Tensor z;
    for (int i = 0; i < 23; i++)
      if (m >> i & 1)
        z.push_back(a[i]);
    int n;
    U u;
    std::cin >> u >> n;
    if (first >= 0) {
      assert(directions(z).count({first, u}));
      z = project(z, first, u);
    }
    int side[24];
    U v[24], edges[24];
    for (int i = 0; i < n; i++)
      std::cin >> side[i] >> v[i] >> edges[i];
    int req;
    std::cin >> req;
    for (int j = 0; j < req; j++) {
      U retained, x;
      int leg;
      std::cin >> retained >> leg >> x;
      Basis b;
      for (int i = 0; i < n; i++)
        if ((retained >> i & 1) && leg == side[i])
          b.add(v[i]);
      assert(outside(b, x));
      InnerSpan probe;
      Tensor dz = project(z, leg, x);
      std::vector<int> fails;
      int tested = 0;
      bool legal = true;
      if (first >= 0 && probe.fails(dz)) {
        legal = false;
        fails = {-1, probe.failed, probe.side, -1, -1};
      }
      U joined = 0;
      for (int i = 0; legal && i < n; i++) {
        if (!(retained >> i & 1))
          continue;
        if (first < 0 && side[i] == leg)
          continue;
        tested++;
        U w = v[i];
        if (side[i] == leg && (w & (x & -x)))
          w ^= x;
        auto p = project(dz, side[i], w);
        if (first >= 0) {
          Lower low;
          if (low.fails(p, 1)) {
            fails = {i, low.leg, low.budget, int(low.address[6]),
                     int(low.address[7])};
            legal = false;
          }
        } else if (probe.fails(p)) {
          fails.insert(fails.end(), {i, probe.failed, probe.side, -1, -1});
          joined |= 1U << i;
          U old;
          do {
            old = joined;
            for (U f = joined; f; f &= f - 1)
              joined |= retained & edges[__builtin_ctz(f)];
          } while (joined != old);
          int seen = 1 << leg;
          for (U f = joined; f; f &= f - 1) {
            int q = 1 << side[__builtin_ctz(f)];
            if (seen & q)
              legal = false;
            seen |= q;
          }
        }
      }
      std::cout << m << " " << retained << " " << leg << " " << x << " "
                << int(legal) << " " << tested;
      for (auto v : fails)
        std::cout << " " << v;
      std::cout << "\n";
    }
  }
}
