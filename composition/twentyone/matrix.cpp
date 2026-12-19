// Rank eight in a twelve-product cover. A repeated label or a dense
// subset of PG(3,2) supplies a candidate for the ninth basis vector.
#define XXI_LIBRARY
#include "../nineteen/matrix.cpp"
struct Trial {
  int hist[9] = {}, reject = 0, old = 0, pairs = 0, lines = 0, sparse = 0,
      span_fail = 0;
  bool sampled = false;
  bool fails(const Space &s) {
    if (s.rank() != 8)
      return false;
    Cut c;
    Basis b;
    c.cache.resize(512);
    for (int i = 0; i < 8; i++) {
      c.companion[i] = s.piv[i];
      b.add(1u << i);
    }
    Probe p(c, b);
    ++hist[p.one_space.rank];
    if (p.one_space.rank || (sampled && hist[0] > 2))
      return false;
    Work work;
    if (test(c, b, work, 12)) {
      ++old;
      return true;
    }
    // Killing a used factor preserves the rank of this cut when it
    // contains no product. The surviving directions must span each leg.
    for (bool flip : {false, true}) {
      Index idx(s, flip);
      Totals stats;
      Basis accepted, all;
      for (Matrix m : s.piv)
        for (auto w = flip ? m : trans(m); w; w >>= 9)
          all.add(w & 511);
      for (U v = 1; v < 512 && accepted.rank < all.rank; ++v)
        if (!outside(all, v) && outside(accepted, v) && idx.allows(v, stats))
          accepted.add(v);
      if (accepted.rank < all.rank) {
        if (!sampled) {
          // Recompute without the indexed entering planes or the suffix
          // ordering. The old slack-three test must also reject the span.
          Basis control;
          for (U v = 1; v < 512; ++v)
            if (!outside(all, v) && outside(control, v)) {
              Cut cut;
              cut.cache.resize(256);
              for (int h = 0; h < 8; h++) {
                Matrix w = flip ? trans(s.piv[h]) : s.piv[h];
                cut.companion[h] =
                    w ^ outer(v, (w >> (9 * __builtin_ctz(v))) & 511);
              }
              Probe q(cut, b);
              if (!reason(q))
                control.add(v);
            }
          if (control.rank == all.rank)
            throw std::runtime_error("span replay");
        }
        ++span_fail;
        return true;
      }
    }
    b.add(256);
    auto passes = [&](Matrix m) {
      c.companion[8] = m;
      std::fill(c.cache.begin() + 256, c.cache.end(), 0);
      Probe q(c, b);
      return reason(q) == 0;
    };
    std::map<Matrix, Family> f;
    for (U j : p.pairs)
      catalogue(c.matrix(j), j, s.piv, f, p.one_space);
    for (auto &[key, a] : f) {
      ++pairs;
      if (passes(a.point))
        return false;
    }
    // With 12 distinct nonzero labels the line relations span the kernel.
    // If all have matrix rank two, there is no rank-three pivot to try.
    if (p.two_space.rank == 8)
      return false;
    Basis low = p.two_space;
    for (U j : p.triples)
      low.add(j);
    if (low.rank < 8 || p.pairs.size() + p.triples.size() < 16) {
      ++sparse;
      return true;
    }
    auto span = [](Matrix m) {
      Basis b;
      for (; m; m >>= 9)
        b.add(m & 511);
      std::vector<U> v = {0};
      for (U x : b.pivot)
        if (x) {
          int n = v.size();
          for (int i = 0; i < n; i++)
            v.push_back(x ^ v[i]);
        }
      v.erase(v.begin());
      return v;
    };
    std::set<Matrix> seen;
    for (U j : p.triples)
      if (outside(p.two_space, j)) {
        Matrix w = c.matrix(j);
        auto a = span(trans(w)), d = span(w);
        for (U x : a)
          for (U y : d) {
            Matrix m = outer(x, y);
            if (mrank(m ^ w) != 2)
              continue;
            Matrix key = reduce(m, s.piv);
            if (f.count(key) || !seen.insert(key).second)
              continue;
            Basis incident;
            for (U k : p.triples)
              if (mrank(c.matrix(k) ^ m) <= 2)
                incident.add(k);
            for (U k : p.pairs)
              if (mrank(c.matrix(k) ^ m) <= 2)
                incident.add(k);
            if (incident.rank < 4)
              continue;
            lines++;
            if (passes(m))
              return false;
          }
      }
    return true;
  }
  void check(const Tensor &t) {
    for (int i = 0; i < 3; i++)
      if (fails(Space(t, i)))
        ++reject;
  }
  void print() {
    for (int i : hist)
      std::cout << " " << i;
    std::cout << " " << reject << " " << old << " " << pairs << " " << lines
              << " " << sparse << " " << span_fail;
  }
};
void forced(Trial &r, const Tensor &t) {
  int n = 0;
  for (auto [i, u] : directions(t)) {
    auto v = project(t, i, u);
    for (auto [j, w] : directions(v)) {
      r.check(project(v, j, w));
      if (++n == 64)
        return;
    }
  }
}
int main() {
  Term a[23];
  for (auto &row : a)
    for (auto &u : row)
      std::cin >> u;
  U m;
  while (std::cin >> m) {
    Tensor t;
    for (int i = 0; i < 23; i++)
      if (m >> i & 1)
        t.push_back(a[i]);
    Trial actual, sampled, plant;
    sampled.sampled = true;
    forced(actual, t);
    std::mt19937 g(m);
    for (int i = 0; i < 3; i++)
      if (Space(t, i).rank() == 8) {
        auto x = active(Space(t, i)), y = active(Space(t, (i + 1) % 3));
        for (int q = 0; q < 32; q++) {
          U u = x[g() % x.size()], v = y[g() % y.size()];
          sampled.check(project(project(t, (i + 1) % 3, u), (i + 2) % 3, v));
        }
      }
    t.pop_back();
    forced(plant, t);
    // Two actual product factors are available even if nothing is forced.
    for (int i = 0; i < 12; i++)
      plant.check(project(project(t, 1, t[i][1]), 2, t[i + 1][2]));
    if (plant.reject)
      return 2;
    std::cout << m;
    actual.print();
    sampled.print();
    plant.print();
    std::cout << "\n";
  }
}
