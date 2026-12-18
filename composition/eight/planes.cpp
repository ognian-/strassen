// Search the three nonzero quotient classes using the rank-two catalogue.
#define COMPOSITION_WINDOW_LIBRARY
#include "../seven/windows.cpp"

struct Family {
  Matrix point;
  Basis differences;
};
struct Counts {
  long long two = 0, productive = 0, pairs = 0, triples = 0, deficit = 0,
            tested = 0, single = 0;
};
static bool outside(const Basis &space, U x) {
  Basis t = space;
  t.add(x);
  return t.rank != space.rank;
}
static Matrix reduce(Matrix x, const std::vector<Matrix> &pivots) {
  for (Matrix v : pivots)
    x = std::min(x, x ^ v);
  return x;
}

// Every nontrivial direction modulo the inside points comes from a pair
// summing to a rank-two matrix. Try all ordered bases of its row span.
static void catalogue(Matrix x, U coord, const std::vector<Matrix> &pivots,
                      std::map<Matrix, Family> &families, const Basis &inside) {
  U b = 0, c = 0;
  for (Matrix v = x; v; v >>= 9) {
    U r = v & 511;
    if (r && !b)
      b = r;
    if (r && r != b)
      c = r;
  }
  U rows[] = {b, c, b ^ c};
  for (U left : rows)
    for (U right : rows)
      if (left < right) {
        U first = 0;
        for (int i = 0; i < 9; i++) {
          U r = (x >> (9 * i)) & 511;
          if (r && r != right)
            first |= 1 << i;
        }
        Matrix a = outer(first, left);
        assert(one(a) && one(x ^ a));
        Matrix key = reduce(a, pivots);
        assert(key);
        families.emplace(key, Family{a, inside})
            .first->second.differences.add(coord);
      }
}

// True iff W is contained in the span of at most r+2 rank-one matrices.
// pivots is an echelon basis of W, with high bits first.
bool fits(const std::vector<Matrix> &pivots, Counts &stats) {
  int r = pivots.size(), n = 1 << r;
  std::vector<Matrix> w(n);
  Basis inside;
  std::vector<U> pairs;
  for (int j = 0; j < r; j++)
    for (int i = 0; i < (1 << j); i++) {
      U k = i + (1 << j);
      w[k] = w[i] ^ pivots[j];
      int rank = mrank(w[k]);
      if (rank == 1)
        inside.add(k);
      if (rank == 2)
        pairs.push_back(k);
    }
  if (inside.rank == r)
    return true;
  if (inside.rank == r - 1) {
    for (int i = 1; i < n; i++)
      if (outside(inside, i) && mrank(w[i]) <= 3)
        return true;
    return false;
  }
  std::map<Matrix, Family> f;
  for (U i : pairs)
    if (outside(inside, i)) {
      ++stats.two;
      catalogue(w[i], i, pivots, f, inside);
    }
  stats.productive += f.size();
  for (auto &[key, a] : f) {
    int d = a.differences.rank;
    if (d == r)
      return true;
    // A single productive class leaves at most one triple direction.
    if (d == r - 1) {
      ++stats.single;
      for (int i = 1; i < n; i++)
        if (outside(a.differences, i) && mrank(a.point ^ w[i]) <= 2)
          return true;
    }
  }
  for (auto i = f.begin(); i != f.end(); ++i)
    for (auto j = std::next(i); j != f.end(); ++j) {
      Matrix z = i->first ^ j->first;
      auto k = f.find(z);
      if (k != f.end() && z < j->first)
        continue;
      ++stats.pairs;
      if (k != f.end())
        ++stats.triples;
      Basis d = i->second.differences;
      auto join = [&](const Family &a) {
        for (U x : a.differences.pivot)
          if (x)
            d.add(x);
      };
      join(j->second);
      if (k != f.end())
        join(k->second);
      if (d.rank == r)
        return true;
      if (d.rank + 1 < r)
        continue;
      ++stats.deficit;
      // If the third class is productive one representative suffices.
      Matrix ab = i->second.point ^ j->second.point;
      Matrix c = k == f.end() ? 0 : k->second.point;
      for (int v = 1; v < n; v++)
        if (outside(d, v)) {
          Matrix third = ab ^ w[v];
          if (c ? third == c : one(third)) {
            ++stats.tested;
            return true;
          }
        }
    }
  return false;
}

#ifndef COMPOSITION_PLANE_LIBRARY
int main() {
  U a[23][3];
  for (auto &row : a)
    for (U &x : row)
      if (!(std::cin >> x) || x == 0 || x > 511)
        return 1;
  Cut cuts[3];
  for (int j = 0; j < 3; j++)
    cuts[j].init(a, j);
  Counts stats;
  std::map<std::pair<int, int>, int> counts;
  const U k = 10;
  for (U mask = (1u << k) - 1; mask < (1u << 23);) {
    Basis b[3];
    int best = 0;
    for (int m = 0; m < 3; m++) {
      b[m] = cuts[m].basis(mask);
      if (b[m].rank > b[best].rank)
        best = m;
    }
    int reason = 0;
    for (int j = 0; j < 3 && !reason; j++) {
      int m = (best + j) % 3;
      reason = cuts[m].test(b[m], 9);
    }
    int r = b[best].rank;
    if (!reason && r == 7) {
      std::vector<Matrix> pivots;
      for (U v : b[best].pivot)
        if (v) {
          Matrix p = reduce(cuts[best].matrix(v), pivots);
          assert(p);
          pivots.push_back(p);
          std::sort(pivots.rbegin(), pivots.rend());
        }
      if (!fits(pivots, stats))
        reason = 6;
    }
    counts[{r, reason}]++;
    if (!reason)
      std::cout << "open " << r << " " << mask << "\n";
    U s = mask & -mask, t = mask + s;
    mask = t | (((mask ^ t) >> 2) / s);
  }
  for (auto &v : counts)
    std::cout << "count " << v.first.first << " " << v.first.second << " "
              << v.second << "\n";
  std::cout << "catalogue " << stats.two << " " << stats.productive << " "
            << stats.pairs << " " << stats.triples << " " << stats.deficit
            << " " << stats.tested << " " << stats.single << "\n";
}
#endif
