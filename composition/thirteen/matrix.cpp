// Necessary test for every active leg of a surviving rank-nine cut.
// Retain at most seven productive quotient labels in one binary 3-space.
#ifndef XIII_SWEEP_LIBRARY
#define FAST_LIBRARY
#include "../eleven/fast.cpp"
#endif
long long tested = 0, catalogues = 0, bypassed = 0;

Matrix transpose9(Matrix x) {
  Matrix y = 0;
  for (U i = 0; x; x >>= 9, i++)
    y |= outer(x & 511, 1u << i);
  return y;
}

bool gains(std::map<Matrix, Family> &f, const Basis &inside) {
  // Three productive classes can always be accommodated. With more
  // than 24 classes just allow the projection (a relaxation).
  if (inside.rank >= 2)
    return true;
  if (f.size() > 24) {
    bypassed++;
    return true;
  }
  std::vector<Matrix> keys;
  int extra = 0;
  for (auto &[m, a] : f) {
    keys.push_back(m);
    extra += a.differences.rank - inside.rank - 1;
  }
  if (extra + inside.rank >= 2)
    return true;
  // With four or five necessary classes, look for a dependent
  // quadruple or triangle. For five, two intersecting triangles
  // are necessary, since any five Fano points contain two lines.
  int lines = 0;
  std::vector<Matrix> sums;
  for (auto x : keys)
    for (auto y : keys)
      if (x < y) {
        Matrix z = x ^ y;
        if (z > y && f.count(z))
          lines++;
        sums.push_back(z);
      }
  if (!extra && !inside.rank)
    return lines >= 2;
  if (lines)
    return true;
  std::sort(sums.begin(), sums.end());
  return std::adjacent_find(sums.begin(), sums.end()) != sums.end();
}

using ProjectedCheck = bool (*)(const std::map<Matrix, Family> &, const Basis &,
                                const std::vector<Matrix> &, const Basis &);
bool spans(Probe &q, bool flip, int rank, decltype(&gains) criterion = gains,
           ProjectedCheck complete = nullptr) {
  auto point = [&](U x) {
    Matrix y = q.c.matrix(x);
    return flip ? transpose9(y) : y;
  };
  std::vector<std::pair<U, Matrix>> pairs;
  std::vector<std::pair<U, Matrix>> entering[512];
  for (U x : q.pairs)
    pairs.push_back({x, point(x)});
  for (U x : q.triples) {
    Matrix z = point(x);
    Basis b;
    for (Matrix m = transpose9(z); m; m >>= 9)
      b.add(m & 511);
    U span[8] = {};
    int n = 1;
    for (U v : b.pivot)
      if (v) {
        for (int j = 0; j < n; j++) {
          span[j + n] = v ^ span[j];
          entering[span[j + n]].push_back({x, z});
        }
        n *= 2;
      }
  }
  std::vector<Matrix> rows;
  Basis active;
  for (U x : q.b.pivot)
    if (x) {
      Matrix y = point(x);
      rows.push_back(y);
      for (Matrix w = transpose9(y); w; w >>= 9)
        active.add(w & 511);
    }
  assert(active.rank == rank);
  bool drops[512] = {};
  U sub[512] = {};
  int dim = 1;
  for (U x : q.one_space.pivot)
    if (x) {
      for (int l = 0; l < dim; l++) {
        U a = sub[l + dim] = x ^ sub[l];
        if (q.c.rank(a) == 1) {
          Matrix y = transpose9(point(a));
          while (!(y & 511))
            y >>= 9;
          drops[y & 511] = true;
        }
      }
      dim *= 2;
    }
  auto possible = [&](U v) {
    tested++;
    if (drops[v])
      return true;
    Basis low = q.two_space;
    for (auto [x, z] : entering[v])
      low.add(x);
    if (low.rank < 5)
      return false;
    if (q.one_space.rank >= (complete ? 3 : 2))
      return true;
    auto project = [&](Matrix y) {
      return y ^ outer(v, (y >> (9 * __builtin_ctz(v))) & 511);
    };
    std::vector<Matrix> piv;
    for (Matrix y : rows) {
      Matrix w = reduce(project(y), piv);
      if (!w)
        return true; // projected rank may fall
      piv.push_back(w);
      std::sort(piv.rbegin(), piv.rend());
    }
    Basis inside = q.one_space;
    for (auto [x, z] : pairs)
      if (one(project(z)))
        inside.add(x);
    if (inside.rank >= (complete ? 3 : 2))
      return true;
    catalogues++;
    std::map<Matrix, Family> f;
    for (auto list : {&pairs, &entering[v]})
      for (auto [x, z] : *list)
        if (outside(inside, x))
          catalogue(project(z), x, piv, f, inside);
    if (inside.rank < 2 && !criterion(f, inside))
      return false;
    if (!complete)
      return true;
    std::vector<Matrix> projected;
    for (auto y : rows)
      projected.push_back(project(y));
    return complete(f, inside, projected, q.b);
  };
  Basis accepted;
  U span[512] = {};
  int n = 1;
  for (U v : active.pivot)
    if (v) {
      for (int j = 0; j < n; j++) {
        U w = span[j + n] = v ^ span[j];
        if (outside(accepted, w) && possible(w))
          accepted.add(w);
        if (accepted.rank == rank)
          return true;
      }
      n *= 2;
    }
  return false;
}

#ifndef XIII_MATRIX_LIBRARY
int main() {
  Survey s;
  for (auto &row : s.a)
    for (auto &x : row)
      if (!(std::cin >> x))
        return 1;
  for (int k = 0; k < 3; k++)
    s.c[k].init(s.a, k);
  U mask;
  int counts[4] = {};
  while (std::cin >> mask) {
    std::vector<std::pair<int, int>> cuts;
    for (int k = 0; k < 3; k++) {
      s.b[k] = s.c[k].basis(mask);
      s.ranks[k] = s.b[k].rank;
      if (s.ranks[k] == 9) {
        Probe q(s.c[k], s.b[k]);
        cuts.push_back({q.two_space.rank, k});
      }
    }
    assert(!cuts.empty());
    std::sort(cuts.begin(), cuts.end());
    int i = 0;
    for (auto [size, k] : cuts) {
      Probe q(s.c[k], s.b[k]);
      ++i;
      if (!spans(q, false, s.ranks[(k + 1) % 3]) ||
          !spans(q, true, s.ranks[(k + 2) % 3]))
        break;
      if (i == (int)cuts.size())
        i = 0;
    }
    counts[i]++;
    if (!i)
      std::cout << mask << "\n";
  }
  std::cout << "stats";
  for (int n : counts)
    std::cout << " " << n;
  std::cout << " " << tested << " " << catalogues << " " << bypassed
            << std::endl;
}
#endif
