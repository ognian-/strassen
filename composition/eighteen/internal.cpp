#define XVIII_LIBRARY
#include "matrix.cpp"
// Work modulo internal products. Productive labels contribute some
// nonzero difference there, isolated labels contribute one point at most.
int diagnose(const Space &s, int &rank, int &labels, int &easy, long long *incident = nullptr) {
  Matrix w[512] = {};
  Basis in;
  std::vector<std::pair<int, U>> points;
  int n = 1;
  for (Matrix x : s.piv) {
    for (int i = 0; i < n; i++) {
      U j = n + i;
      int r = mrank(w[j] = x ^ w[i]);
      if (r == 1)
        in.add(j);
      points.emplace_back(r, j);
    }
    n *= 2;
  }
  rank = in.rank;
  if (rank < 5)
    return -1;
  Basis cheapest;
  easy = 0;
  std::sort(points.begin(), points.end());
  for (auto [r, j] : points)
    if (outside(cheapest, j)) {
      cheapest.add(j);
      easy += r;
    }
  std::map<Matrix, Family> f;
  for (auto [r, j] : points)
    if (r == 2 && outside(in, j))
      catalogue(w[j], j, s.piv, f, in);
  labels = f.size();
  if (rank == 9)
    return 0;
  // An optimal basis of productive labels modulo W uses <=3 keys.
  // Complete each such span with all its productive points.
  std::map<Matrix, U> coords;
  for (U i = 0; i < 512; i++)
    coords.emplace(w[i], i);
  for (auto i = f.begin(); i != f.end(); ++i) {
    if (i->second.differences.rank == 9)
      return 1;
    for (auto j = std::next(i); j != f.end(); ++j) {
      Basis b = i->second.differences;
      merge18(b, j->second.differences);
      auto close = [&](Basis &q, Matrix key, Matrix pt) {
        auto it = f.find(key);
        if (it != f.end()) {
          merge18(q, it->second.differences);
          q.add(coords.at(pt ^ it->second.point));
        }
      };
      close(b, i->first ^ j->first, i->second.point ^ j->second.point);
      if (b.rank == 9)
        return 1;
      for (auto k = std::next(j); k != f.end(); ++k) {
        if (k->first == (i->first ^ j->first))
          continue;
        Basis c = b;
        merge18(c, k->second.differences);
        close(c, i->first ^ k->first, i->second.point ^ k->second.point);
        close(c, j->first ^ k->first, j->second.point ^ k->second.point);
        close(c, i->first ^ j->first ^ k->first,
              i->second.point ^ j->second.point ^ k->second.point);
        if (c.rank == 9)
          return 1;
      }
    }
  }
  if (easy <= 12)
    return 2;
  Cut cut;
  cut.cache.resize(1024);
  Basis ids;
  for (int i = 0; i < 10; i++) {
    ids.add(1u << i);
    if (i < 9)
      cut.companion[i] = s.piv[i];
  }
  for (auto &[key, a] : f) {
    cut.companion[9] = a.point;
    std::fill(cut.cache.begin() + 512, cut.cache.end(), 0);
    Work work;
    if (!test(cut, ids, work, 12))
      return 3;
  }
  Basis two = in, three = in;
  for (auto [r, j] : points) {
    if (r <= 2)
      two.add(j);
    if (r <= 3)
      three.add(j);
  }
  if (three.rank < 9)
    return 4;
  // If rank-two points do not span, a full line must sum to
  // a rank-three element of W. Enumerate its possible summands.
  auto span = [](Matrix m) {
    Basis b;
    for (; m; m >>= 9)
      b.add(m & 511);
    std::vector<U> v = {0};
    for (auto x : b.pivot)
      if (x) {
        int n = v.size();
        for (int i = 0; i < n; i++)
          v.push_back(x ^ v[i]);
      }
    v.erase(v.begin());
    return v;
  };
  std::set<Matrix> tested;
  auto attempt = [&](Matrix pt) {
    Matrix key = reduce(pt, s.piv);
    if (!key || f.count(key) || !tested.insert(key).second)
      return false;
    // Optional XIX filter for the seven isolated labels. Each point
    // must support three independent incident lines modulo the inside.
    if (incident && rank == 5 && two.rank < 9) {
      incident[0]++;
      Basis gain = in;
      for (auto [r, j] : points)
        if (r <= 3 && outside(gain, j) && mrank(pt ^ w[j]) <= 2)
          gain.add(j);
      if (gain.rank < 8) {
        incident[1]++;
        return false;
      }
    }
    cut.companion[9] = pt;
    std::fill(cut.cache.begin() + 512, cut.cache.end(), 0);
    Work work;
    return !test(cut, ids, work, 12);
  };
  for (auto [r, j] : points)
    if (r == 3 && outside(two, j)) {
      auto cols = span(trans(w[j])), rows = span(w[j]);
      for (U x : cols)
        for (U y : rows) {
          Matrix pt = outer(x, y);
          if (mrank(pt ^ w[j]) == 2 && attempt(pt))
            return 5;
        }
    }
  if (two.rank < 9)
    return 6;
  // In the remaining rank-five case the three lines through any
  // occupied point are independent modulo the internal products.
  assert(rank == 5);
  auto col = std::vector<U>{0}, row = col;
  auto activeFactors = [&](bool flip) {
    Basis b;
    for (auto v : s.piv)
      for (auto x = flip ? trans(v) : v; x; x >>= 9)
        b.add(x & 511);
    std::vector<U> out = {0};
    for (auto x : b.pivot)
      if (x) {
        int n = out.size();
        for (int i = 0; i < n; i++)
          out.push_back(out[i] ^ x);
      }
    out.erase(out.begin());
    return out;
  };
  col = activeFactors(true);
  row = activeFactors(false);
  std::vector<U> possible;
  for (auto [r, j] : points)
    if (r <= 3 && outside(in, j))
      possible.push_back(j);
  for (U x : col)
    for (U y : row) {
      Matrix pt = outer(x, y);
      Basis gain = in;
      for (auto j : possible)
        if (mrank(pt ^ w[j]) <= 2)
          gain.add(j);
      if (gain.rank >= 8 && attempt(pt))
        return 7;
    }
  return 8;
}
#ifndef XIX_LIBRARY
int main() {
  Term a[23];
  for (auto &row : a)
    for (auto &u : row)
      std::cin >> u;
  U m;
  while (std::cin >> m) {
    Tensor t;
    for (int j = 0; j < 23; j++)
      if (m >> j & 1)
        t.push_back(a[j]);
    std::set<std::pair<int, U>> forced;
    for (int i = 0; i < 3; i++)
      for (auto p : Space(t, i).inside()) {
        auto [x, y] = factors(p);
        forced.emplace((i + 1) % 3, x);
        forced.emplace((i + 2) % 3, y);
      }
    for (auto [i, u] : forced) {
      Tensor v = project(t, i, u);
      for (int k = 0; k < 3; k++) {
        Space s(v, k);
        if (s.rank() != 9)
          continue;
        int rank, labels, easy;
        int r = diagnose(s, rank, labels, easy);
        if (r >= 0)
          std::cout << m << " " << i << " " << u << " " << k << " " << rank
                    << " " << labels << " " << easy << " " << r << "\n";
      }
    }
  }
}
#endif
