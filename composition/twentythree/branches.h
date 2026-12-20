// Forced quotients on the lower-dimensional strata, with exact direct covers.
#define XXI_LIBRARY
#include "../nineteen/matrix.cpp"
#include <iostream>

using Slices = std::array<Matrix, 9>;
Slices slices(const Tensor &t) {
  Slices z{};
  for (auto a : t)
    for (U v = a[0]; v; v &= v - 1)
      z[__builtin_ctz(v)] ^= outer(a[1], a[2]);
  return z;
}
int cover(Tensor t) {
  auto key = slices(t);
  size_t before;
  do {
    before = t.size();
    for (int i = 0; i < 3; i++) {
      std::map<std::pair<U, U>, U> tab;
      int j = (i + 1) % 3, k = (i + 2) % 3;
      for (auto a : t)
        if (a[0] && a[1] && a[2])
          tab[{a[j], a[k]}] ^= a[i];
      t.clear();
      for (auto [b, u] : tab)
        if (u) {
          Term a{};
          a[i] = u;
          a[j] = b.first;
          a[k] = b.second;
          t.push_back(a);
        }
    }
  } while (t.size() < before);
  assert(key == slices(t));
  return t.size();
}
struct Lower {
  long long calls[3] = {}, covered[3] = {}, tested[3] = {}, pruned[3] = {};
  U address[8] = {};
  int leg = -1, rank = 0, budget = 0;
  bool fails(const Tensor &t, int d = 0) {
    ++calls[d];
    if (cover(t) <= 12 - d) {
      ++covered[d];
      return false;
    }
    for (int i = 0; i < 3; i++) {
      Space s(t, i);
      int r = s.rank(), b = 12 - d;
      if (r + 3 < b)
        continue;
      assert(r >= 7 && r <= 9 && r < b);
      ++tested[d];
      Cut c;
      Basis a;
      Work w;
      c.cache.resize(1 << r);
      for (int j = 0; j < r; j++) {
        a.add(1u << j);
        c.companion[j] = s.piv[j];
      }
      int why = 0;
      if (r + 3 == b) {
        Probe p(c, a);
        why = reason(p);
      } else
        why = test(c, a, w, b);
      if (why) {
        leg = i;
        rank = r;
        budget = b;
        return true;
      }
    }
    if (d == 2)
      return false;
    int n = 0;
    for (auto [k, v] : directions(t)) {
      if (n++ >= 12) {
        ++pruned[d];
        break;
      }
      address[4 + 2 * d] = k;
      address[5 + 2 * d] = v;
      if (fails(project(t, k, v), d + 1))
        return true;
    }
    return false;
  }
  void report() {
    for (auto a : {calls, covered, tested, pruned})
      for (int i = 0; i < 3; i++)
        std::cout << " " << a[i];
    std::cout << " " << leg << " " << rank << " " << budget;
    for (auto x : address)
      std::cout << " " << x;
  }
};
Tensor plant(Tensor t) {
  t.pop_back();
  auto w = t.back();
  w[0] = w[0] == 1 ? 2 : 1;
  t.back()[0] ^= w[0];
  t.push_back(w);
  return t;
}
