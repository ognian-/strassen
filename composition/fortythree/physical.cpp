// Remove the three named physical products before projecting the remaining
// basis directions. All operations here are over the binary field.
#define XXIII_CHECK_SPAN
#include "../twentythree/replay.cpp"
#include <set>
bool deficient(const Space &q) {
  std::vector<Matrix> piv;
  for (auto m : q.inside()) {
    m = reduce(m, piv);
    if (m) {
      piv.push_back(m);
      std::sort(piv.rbegin(), piv.rend());
    }
  }
  return int(piv.size()) < q.rank();
}

int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      std::cin >> u;
  U m, u, v[7];
  int s, k, h, j;
  while (std::cin >> m >> s >> u) {
    Tensor t;
    for (int i = 0; i < 23; i++)
      if (m >> i & 1)
        t.push_back(a[i]);
    t = project(t, s, u);
    for (auto &x : v)
      std::cin >> x;
    Term forced;
    U y, z;
    std::cin >> k >> h >> y >> j >> z;
    assert(s != h && j != h && s != j && k < 7);
    forced[s] = v[k];
    forced[h] = y;
    forced[j] = z;
    t.push_back(forced);
    int count, r;
    std::cin >> r >> y >> z;
    Term extra;
    extra[s] = v[r];
    extra[h] = y;
    extra[j] = z;
    t.push_back(extra);
    std::cin >> count;
    std::cout << m;
    std::set<std::vector<Matrix>> rejected;
    while (count--) {
      bool hit = false;
      int f, g, bits;
      std::cin >> f >> g >> bits >> y >> z;
      U diff, other;
      std::cin >> diff >> other;
      t[t.size() - 2][h] = forced[h] ^ diff;
      t.back()[h] = extra[h] ^ other;
      assert(t[t.size() - 2][h] && t.back()[h]);
      auto coord = [&](int mask) {
        U x = 0;
        for (int i = 0; i < 7; i++)
          if (mask >> i & 1)
            x ^= v[i];
        return x;
      };
      t[t.size() - 2][s] = coord(f);
      t.back()[s] = coord(g);
      Term next;
      next[s] = coord(bits);
      assert(coord(f) && coord(g) && coord(bits) && coord(f ^ g) &&
             coord(g ^ bits) && coord(f ^ bits) && coord(f ^ g ^ bits));
      next[h] = y;
      next[j] = z;
      int failed = -1, side = -1;
      for (int mask = 0; mask < 128; mask++) {
        if (mask & (f | g | bits))
          continue;
        Tensor w = t;
        w.push_back(next);
        int budget = 10 - __builtin_popcount(mask);
        U p[7];
        std::copy(v, v + 7, p);
        for (int i = 0; i < 7; i++)
          if (mask >> i & 1) {
            assert(p[i]);
            w = project(w, s, p[i]);
            for (int l = i + 1; l < 7; l++)
              if (p[l] & (p[i] & -p[i]))
                p[l] ^= p[i];
          }
        if (cover(w) <= budget)
          continue;
        for (int i = 0; i < 3; i++) {
          Space q(w, i);
          auto key = q.piv;
          if (!i && !mask) {
            for (int j = int(key.size()) - 1; j >= 0; --j)
              for (int k = 0; k < j; k++)
                key[k] = std::min(key[k], key[k] ^ key[j]);
            if (rejected.count(key)) {
              failed = side = 0;
              hit = true;
              break;
            }
          }
          int r = q.rank();
          if (r > budget || (r == budget && r >= 6 && deficient(q)) ||
              (r >= 7 && r < budget && r + 3 >= budget && rejects(q, budget))) {
            if (!i && !mask)
              rejected.insert(key);
            failed = mask;
            side = i;
            break;
          }
        }
        if (failed >= 0)
          break;
      }
      std::cout << " " << failed << " " << side << " " << hit;
    }
    std::cout << std::endl;
  }
}
