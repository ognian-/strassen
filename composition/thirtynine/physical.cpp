// Remove the three named physical products before projecting the remaining
// basis directions. All operations here are over the binary field.
#define XXIII_CHECK_SPAN
#include "../twentythree/replay.cpp"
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
    int l, count, r;
    std::cin >> r >> y >> z;
    Term extra;
    extra[s] = v[r];
    extra[h] = y;
    extra[j] = z;
    t.push_back(extra);
    std::cin >> count;
    std::cout << m;
    while (count--) {
      std::cin >> l >> y >> z;
      const int other = l / 8 - 1;
      l %= 8;
      assert(0 <= other && other < 7 && l != other);
      assert(l != k && r != l && r != k);
      Term next;
      next[s] = v[l] ^ v[other];
      next[h] = y;
      next[j] = z;
      int lower = 0;
      Tensor test = t;
      test.push_back(next);
      for (int d = 0; d < 3; d++) {
        Space a(test, d);
        Matrix table[512] = {};
        int width = 1, minrank = 9;
        for (auto pivot : a.piv) {
          for (int q = 0; q < width; q++) {
            auto z = table[width + q] = table[q] ^ pivot;
            minrank = std::min(minrank, mrank(z));
          }
          width *= 2;
        }
        if (a.rank())
          lower = std::max(lower, a.rank() + minrank - 1);
      }
      int failed = -1, side = -1;
      for (int mask = 0; mask < 128; mask++) {
        if ((mask >> r & 1) || (mask >> k & 1) || (mask >> l & 1) ||
            (mask >> other & 1))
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
          int r = q.rank();
          if (r > budget || (r == budget && r >= 6 && deficient(q)) ||
              (r >= 7 && r < budget && r + 3 >= budget && rejects(q, budget))) {
            failed = mask;
            side = i;
            break;
          }
        }
        if (failed >= 0)
          break;
      }
      std::cout << " " << failed << " " << side << " " << lower;
    }
    std::cout << std::endl;
  }
}
