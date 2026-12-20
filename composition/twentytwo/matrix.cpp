// Two nested spanning requirements, with an additional spanning test after two
// projections.
#define XXI_LIBRARY
#include "../nineteen/matrix.cpp"
#include <iostream>

struct Nested {
  long long pairs = 0, nopoint = 0, old = 0, rejected = 0, calls = 0;
  U first = 0, second = 0, last = 0;
  bool coarse(const Space &s) {
    // At most seven nonzero quotient labels among eleven independent
    // products. Hence after the third projection, rank <=2 must span four.
    Matrix sub[256] = {};
    Basis two;
    std::vector<std::pair<U, Matrix>> three;
    U n = 1;
    for (auto p : s.piv) {
      for (U j = 0; j < n; j++) {
        auto m = sub[n + j] = sub[j] ^ p;
        int r = mrank(m);
        if (r <= 2)
          two.add(n + j);
        if (two.rank >= 4)
          return false;
        if (r == 3)
          three.emplace_back(n + j, m);
      }
      n *= 2;
    }
    for (bool flip : {false, true}) {
      Basis possible, all;
      for (Matrix m : s.piv)
        for (auto x = flip ? m : trans(m); x; x >>= 9)
          all.add(x & 511);
      Basis low[512];
      bool used[512] = {};
      for (auto [j, w] : three) {
        Basis b;
        for (auto x = flip ? w : trans(w); x; x >>= 9)
          b.add(x & 511);
        U pts[8] = {};
        int size = 1;
        for (auto y : b.pivot)
          if (y) {
            for (int i = 0; i < size; i++) {
              U v = pts[size + i] = pts[i] ^ y;
              if (!used[v]) {
                low[v] = two;
                used[v] = true;
              }
              low[v].add(j);
              if (low[v].rank >= 4)
                possible.add(v);
            }
            size *= 2;
          }
      }
      if (possible.rank < all.rank) {
        ++old;
        return true;
      }
    }
    return false;
  }
  bool fails(const Space &s) {
    if (s.rank() != 8 || !s.inside().empty())
      return false;
    ++nopoint;
#if defined(XXII_HARD)
    if (coarse(s))
      return true;
#elif defined(XXII_AUTOMATIC)
    // Only the passes can certify a conclusion in this mode.
    return true;
#else
    // Up to 16 full XXI tests per actual window. For later branches use
    // the first necessary rank condition of the same spanning test.
    if (nopoint > 16)
      return coarse(s);
#endif
    for (bool flip : {false, true}) {
      Index idx(s, flip);
      Totals stats;
      Basis accepted, all;
      for (Matrix m : s.piv)
        for (auto w = flip ? m : trans(m); w; w >>= 9)
          all.add(w & 511);
      for (U v = 1; v < 512 && accepted.rank < all.rank; ++v)
        if (!outside(all, v) && outside(accepted, v)) {
          calls++;
          if (idx.allows(v, stats))
            accepted.add(v);
        }
      if (accepted.rank < all.rank) {
        ++rejected;
        return true;
      }
    }
    return false;
  }
  bool excluded(const Tensor &t, int depth) {
    if (depth == 2) {
      ++pairs;
      // Only untouched leg 0 can have rank eight, since each step
      // projects out a nonzero vector in the active factor space.
      return fails(Space(t, 0));
    }
    auto points = active(Space(t, depth));
    Basis keep;
    // Favor active directions present in the given expansion.
    bool known[512] = {};
    for (auto term : t)
      known[term[depth + 1]] = true;
    std::stable_partition(points.begin(), points.end(),
                          [&](U x) { return known[x]; });
    for (U v : points)
      if (outside(keep, v)) {
        if (!excluded(project(t, depth + 1, v), depth + 1)) {
          keep.add(v);
          if (depth == 1)
            last = v;
          if (depth == 0 && !first) {
            first = v;
            second = last;
          }
          if ((1u << keep.rank) == points.size() + 1)
            return false;
        }
      }
    return (1u << keep.rank) != points.size() + 1;
  }
};

int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &x : t)
      std::cin >> x;
  U mask;
  while (std::cin >> mask) {
    Tensor t;
    for (int i = 0; i < 23; i++)
      if (mask >> i & 1)
        t.push_back(a[i]);
    // Rotate an actual rank-eight cut into leg zero.
    int k = 0;
    while (k < 3 && Space(t, k).rank() != 8)
      k++;
    if (k == 3)
      return 2;
    for (auto &v : t)
      std::rotate(v.begin(), v.begin() + k, v.end());
    Nested test;
    bool reject = test.excluded(t, 0);
#ifdef XXII_AUTOMATIC
    std::cout << mask << " " << reject << " " << k << " " << test.pairs << " "
              << test.nopoint << " " << test.old << " " << test.rejected << " "
              << test.calls << " " << test.first << " " << test.second << "\n";
#else
    // Known 14-term completion. Split one of its terms for the input control.
    t.pop_back();
    auto w = t.back();
    U y = w[0] == 1 ? 2 : 1;
    t.back()[0] ^= y;
    w[0] = y;
    t.push_back(w);
    Nested plant;
    plant.nopoint = 15;
    if (plant.excluded(t, 0))
      return 3;
    // Every direct pair of different planted summands has a 12-term projected
    // cover.
    int actual = 0;
    for (int i = 0; i < 14; i++) {
      auto z = project(project(t, 1, t[i][1]), 2, t[(i + 1) % 14][2]);
      if (plant.fails(Space(z, 0)))
        return 4;
      actual++;
    }
    std::cout << mask << " " << reject << " " << k << " " << test.pairs << " "
              << test.nopoint << " " << test.old << " " << test.rejected << " "
              << test.calls << " " << test.first << " " << test.second << " "
              << plant.pairs << " " << actual << "\n";
#endif
  }
}
