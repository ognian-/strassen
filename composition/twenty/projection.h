// Hash by all labelled slices, including their order. Projections commute
// on distinct legs, and repeated paths may reach the identical tensor.
using SliceKey = std::array<Matrix, 9>;
SliceKey slices(const Tensor &t) {
  SliceKey a = {};
  for (auto term : t)
    for (U v = term[0]; v; v &= v - 1)
      a[__builtin_ctz(v)] ^= outer(term[1], term[2]);
  return a;
}
struct Record {
  int trials = 0, low = 0, high = 0, eight = 0, deep = 0, tests = 0, reused = 0;
  long long incident[2] = {};
  void extra() {
    std::cout << " " << eight << " " << deep << " " << tests << " " << reused;
  }
  bool deeper(const Tensor &t) {
    // Budget 11 after one further mandatory projection. Only take
    // another step when a rank-eight slice space is still available.
    int n = 0;
    for (auto [i, u] : directions(t)) {
      if (n++ == 4)
        break;
      Tensor v = project(t, i, u);
      ++deep;
      bool keep = false;
      for (int k = 0; k < 3; k++) {
        Space s(v, k);
        if (s.rank() != 8)
          continue;
        keep = true;
        Cut c;
        Basis b;
        c.cache.resize(256);
        for (int h = 0; h < 8; h++) {
          c.companion[h] = s.piv[h];
          b.add(1u << h);
        }
        Probe probe(c, b);
        if (reason(probe))
          return true;
      }
      if (!keep)
        continue;
      int m = 0;
      for (auto [j, w] : directions(v)) {
        if (m++ == 8)
          break;
        Tensor z = project(v, j, w);
        for (int k = 0; k < 3; k++) {
          Space s(z, k);
          if (s.rank() != 8)
            continue;
          ++tests;
          Cut c;
          Basis b;
          Work work;
          c.cache.resize(256);
          for (int h = 0; h < 8; h++) {
            c.companion[h] = s.piv[h];
            b.add(1u << h);
          }
          if (test(c, b, work, 10))
            return true;
        }
      }
    }
    return false;
  }
  // At budget twelve the viable projections must span an active
  // leg. Repeat for the next projection, even when nothing is forced.
  int span(const Tensor &t, int depth) {
    if (depth == 2) {
      ++eight;
      Cut c;
      Basis b;
      Work work;
      for (int k = 0; k < 3; k++) {
        Space s(t, k);
        if (s.rank() != 8)
          continue;
        c.cache.assign(256, 0);
        for (int h = 0; h < 8; h++) {
          c.companion[h] = s.piv[h];
          b.add(1u << h);
        }
        if (test(c, b, work, 12))
          return 1;
      }
      return deeper(t);
    }
    Space s(t, depth);
    auto a = active(s);
    Basis b;
    for (U v : a)
      if (outside(b, v)) {
        if (!span(project(t, depth + 1, v), depth + 1))
          b.add(v);
        if ((1u << b.rank) == a.size() + 1)
          return 0;
      }
    return (1u << b.rank) != a.size() + 1;
  }
  int check(const Tensor &t) {
    bool small = true;
    for (int k = 0; k < 3; k++)
      small &= Space(t, k).rank() <= 8;
    if (small && span(t, 0))
      return 12;
    std::set<SliceKey> seen;
    for (auto [i, u] : directions(t)) {
      Tensor v = project(t, i, u);
      for (auto [j, w] : directions(v)) {
        Tensor z = project(v, j, w);
        ++trials;
        if (!seen.insert(slices(z)).second) {
          ++reused;
          continue;
        }
        bool step = false;
        for (int k = 0; k < 3; k++) {
          Space s(z, k);
          int n = s.rank();
          if (n != (small ? 8 : 9))
            continue;
          Cut c;
          Basis b;
          Work work;
          c.cache.resize(1 << n);
          for (int h = 0; h < n; h++) {
            c.companion[h] = s.piv[h];
            b.add(1u << h);
          }
          if (small) {
            ++eight;
            if (test(c, b, work, 12))
              return 10;
            step = true;
            continue;
          }
          Probe p(c, b);
          if (p.one_space.rank < 5) {
            ++low;
            if (int r = reason(p))
              return r;
          } else if (p.one_space.rank <= 6) {
            ++high;
            int r, l, e;
            int result = diagnose(s, r, l, e, incident);
            if (result == 4 || result == 6 || result == 8)
              return result;
          }
        }
        if (step && deeper(z))
          return 11;
        if (trials - reused >= (small ? 12 : 96))
          return 0;
      }
    }
    return 0;
  }
};
