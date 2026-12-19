// Stratify eleven-product windows by largest flattening. Reuse the audited
// rank-two splitting routine, but prune pairs by dimension before joining.
#define COMPOSITION_PLANE_LIBRARY
#include "../eight/planes.cpp"
#include <random>
#include <tuple>
struct Work {
  long long classes = 0, pairs = 0, joins = 0, checks = 0;
};
using Row = std::pair<Matrix, Family>;
int test(Cut &cut, Basis &b, Work &work, int budget = 10) {
  int slack = budget - b.rank;
  assert(slack >= 1);
  int r = b.rank, n = 1;
  assert(r <= 10);
  U space[1024] = {}, two[1024];
  int count = 0;
  Basis low, in;
  std::vector<Matrix> piv;
  for (auto v : b.pivot)
    if (v) {
      for (int j = 0; j < n; j++) {
        U x = space[j + n] = space[j] ^ v;
        int rank = cut.rank(x);
        if (rank <= slack + 1)
          low.add(x);
        if (rank == 1)
          in.add(x);
        if (rank == 2)
          two[count++] = x;
      }
      n *= 2;
    }
  if (low.rank < r)
    return 3;
  if (slack > 2 || in.rank == r)
    return 0;
  int need = r + 1 - in.rank;
  if (slack == 1 && count * 2 < need * (need - 1))
    return 4;
  if (slack == 2 && in.rank == r - 1)
    return 0;
  for (auto v : b.pivot)
    if (v) {
      Matrix p = reduce(cut.matrix(v), piv);
      assert(p);
      piv.push_back(p);
      std::sort(piv.rbegin(), piv.rend());
    }
  std::map<Matrix, Family> f;
  for (int j = 0; j < count; j++)
    if (outside(in, two[j]))
      catalogue(cut.matrix(two[j]), two[j], piv, f, in);
  work.classes += f.size();
  for (auto &[key, a] : f) {
    int d = a.differences.rank;
    if (d == r)
      return 0;
    if (slack == 2 && d == r - 1)
      for (int i = 1; i < n; i++)
        if (outside(a.differences, space[i]) &&
            mrank(a.point ^ cut.matrix(space[i])) <= 2)
          return 0;
  }
  if (slack == 1)
    return 5;
  std::vector<Row> rows(f.begin(), f.end());
  std::sort(rows.begin(), rows.end(), [](auto &a, auto &b) {
    int i = a.second.differences.rank, j = b.second.differences.rank;
    return i == j ? a.first < b.first : i > j;
  });
  work.pairs += rows.size() * (rows.size() - 1) / 2;
  for (int i = 0; i < int(rows.size()); i++) {
    auto &[p, a] = rows[i];
    for (int j = i + 1; j < int(rows.size()); j++) {
      auto &[q, c] = rows[j];
      int x = a.differences.rank, y = c.differences.rank;
      // The first two productive classes have greatest gains over U.
      if (x + 2 * (y - in.rank) < r - 1)
        break;
      auto k = f.find(p ^ q);
      if (k != f.end()) {
        int z = k->second.differences.rank;
        if (z > y || (z == y && (p ^ q) < q))
          continue;
        if (x + y + z - 2 * in.rank < r - 1)
          continue;
      } else if (x + y - in.rank < r - 1)
        continue;
      ++work.joins;
      Basis d = a.differences;
      for (U v : c.differences.pivot)
        if (v)
          d.add(v);
      if (k != f.end())
        for (U v : k->second.differences.pivot)
          if (v)
            d.add(v);
      if (d.rank == r)
        return 0;
      if (d.rank == r - 1) {
        ++work.checks;
        for (int u = 1; u < n; u++)
          if (outside(d, space[u])) {
            Matrix mate = a.point ^ c.point ^ cut.matrix(space[u]);
            if (k == f.end() ? one(mate) : k->second.point == mate)
              return 0;
          }
      }
    }
  }
  return 6;
}

#ifndef NINE_LIBRARY
int main(int argc, char **argv) {
  U a[23][3];
  for (auto &row : a)
    for (auto &v : row)
      if (!(std::cin >> v))
        return 1;
  Cut cuts[3];
  for (int i = 0; i < 3; i++)
    cuts[i].init(a, i);
  U cap = std::stoul(argv[1]);
  std::mt19937 rng(901);
  std::vector<U> bins[10];
  for (U mask = (1u << 11) - 1; mask < (1u << 23);) {
    int r = 0;
    for (auto &c : cuts) {
      r = std::max(r, c.basis(mask).rank);
      if (r == 9)
        break;
    }
    bins[r].push_back(mask);
    U s = mask & -mask, t = mask + s;
    mask = t | (((mask ^ t) >> 2) / s);
  }
  for (int r = 9; r >= 0; r--)
    if (!bins[r].empty()) {
      auto &m = bins[r];
      U n = m.size();
      if (cap && n > cap) {
        for (U i = 0; i < cap; i++)
          std::swap(m[i], m[i + rng() % (n - i)]);
        m.resize(cap);
        std::sort(m.begin(), m.end());
      }
      Work w;
      std::map<int, int> counts;
      for (U mask : m) {
        Basis b[3];
        int best = 0;
        for (int j = 0; j < 3; j++) {
          b[j] = cuts[j].basis(mask);
          if (b[j].rank > b[best].rank)
            best = j;
        }
        int why = test(cuts[best], b[best], w);
        if (!why && r < 8)
          for (int j = 1; j < 3 && !why; j++)
            why = test(cuts[(best + j) % 3], b[(best + j) % 3], w);
        counts[why]++;
        if (!why)
          std::cout << "open " << r << " " << mask << "\n";
      }
      std::cout << "stratum " << r << " " << n << " " << m.size() << " "
                << w.classes << " " << w.pairs << " " << w.joins << " "
                << w.checks;
      for (int i : {0, 3, 4, 5, 6})
        std::cout << " " << counts[i];
      std::cout << std::endl;
    }
}
#endif
