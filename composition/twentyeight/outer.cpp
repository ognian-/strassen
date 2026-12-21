// Extend either maximum by the same non-basis vector. Cache each cross
// projection.
#include "../twentythree/forced.h"
int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      std::cin >> u;
  U m;
  while (std::cin >> m) {
    Tensor z;
    for (int i = 0; i < 23; i++)
      if (m >> i & 1)
        z.push_back(a[i]);
    int n, side[24], cnt;
    U v[24], edges[24];
    std::cin >> n;
    for (int i = 0; i < n; i++)
      std::cin >> side[i] >> v[i] >> edges[i];
    std::cin >> cnt;
    std::map<std::tuple<int, U, int>, std::pair<int, int>> tests;
    for (int r = 0; r < cnt; r++) {
      U kept, x;
      int leg;
      std::cin >> kept >> leg >> x;
      Basis b;
      U group = 0, contacts = 0;
      for (int i = 0; i < n; i++)
        if (kept >> i & 1 && side[i] == leg) {
          b.add(v[i]);
          group |= 1u << i;
          contacts |= edges[i];
        }
      assert(outside(b, x));
      Tensor dz = project(z, leg, x);
      U joined = 0;
      int tested = 0, fresh = 0;
      bool ok = true;
      std::vector<int> fails;
      for (U p : {kept & ~group & contacts, kept & ~group & ~contacts}) {
        while (ok && p) {
          int i = __builtin_ctz(p);
          p &= p - 1;
          auto key = std::make_tuple(leg, x, i);
          tested++;
          if (!tests.count(key)) {
            InnerSpan probe;
            fresh++;
            if (probe.fails(project(dz, side[i], v[i])))
              tests[key] = {probe.failed, probe.side};
            else
              tests[key] = {-1, -1};
          }
          auto [h, j] = tests[key];
          if (h < 0)
            continue;
          fails.insert(fails.end(), {i, h, j});
          joined |= 1u << i;
          U prev;
          do {
            prev = joined;
            for (U f = joined; f; f &= f - 1)
              joined |= kept & edges[__builtin_ctz(f)];
          } while (prev != joined);
          int seen = 1 << leg;
          for (U f = joined; f; f &= f - 1) {
            int bit = 1 << side[__builtin_ctz(f)];
            if (seen & bit)
              ok = false;
            seen |= bit;
          }
        }
      }
      std::cout << m << " " << kept << " " << leg << " " << x << " " << ok
                << " " << tested << " " << fresh;
      for (int t : fails)
        std::cout << " " << t;
      std::cout << "\n";
    }
  }
}
