#ifndef XI_COVER_INCLUDED
#define XI_COVER_INCLUDED
// Budget twelve. A repeated nonzero quotient label gives a rank-ten
// extension. Before building it, test the span of its low-rank directions.
#ifndef NINE_LIBRARY
#define NINE_LIBRARY
#include "../nine/windows.cpp"
#endif

struct Probe {
  Cut &c;
  Basis b, one_space, two_space;
  std::vector<U> pairs, triples;
  Probe(Cut &c, Basis b) : c(c), b(b) {
    U w[512] = {};
    int n = 1;
    for (U v : b.pivot)
      if (v) {
        for (int j = 0; j < n; j++) {
          U x = w[j + n] = w[j] ^ v;
          int r = c.rank(x);
          if (r == 1)
            one_space.add(x);
          if (r <= 2)
            two_space.add(x);
          if (r == 2)
            pairs.push_back(x);
          if (r == 3)
            triples.push_back(x);
        }
        n *= 2;
      }
    pairs.erase(std::remove_if(pairs.begin(), pairs.end(),
                               [&](U x) { return !outside(one_space, x); }),
                pairs.end());
  }
  auto key() const {
    return std::make_tuple(two_space.rank >= 5, one_space.rank >= 5,
                           two_space.rank, pairs.size());
  }
};
long long probes = 0, planes = 0;
int reason(Probe &p) {
  int r = p.b.rank;
  assert(r >= 7 && r <= 9);
  // At most seven nonzero quotient labels. All but one in each
  // class, together with the internal points, give independent low ranks.
  if (p.two_space.rank < r - 4)
    return 1;
  if (p.one_space.rank >= r - 4)
    return 0;
  std::vector<Matrix> piv;
  Cut next;
  Basis unit;
  for (auto v : p.b.pivot)
    if (v) {
      Matrix a = p.c.matrix(v);
      next.companion[piv.size()] = a;
      piv.push_back(reduce(a, piv));
      std::sort(piv.rbegin(), piv.rend());
    }
  next.cache.resize(2 << r);
  for (int j = 0; j <= r; j++)
    unit.add(1u << j);
  std::map<Matrix, Family> f;
  for (U x : p.pairs)
    catalogue(p.c.matrix(x), x, piv, f, p.one_space);
  Work work;
  // The one-dimensional extension has at most three external classes at budget
  // r+3, so its low points must span at least r dimensions.
  for (auto &[key, a] : f) {
    probes++;
    Basis low = p.two_space;
    for (U x : p.triples) {
      if (low.rank >= r - 1)
        break;
      if (outside(low, x) && mrank(a.point ^ p.c.matrix(x)) == 2)
        low.add(x);
    }
    if (low.rank < r - 1)
      continue;
    planes++;
    next.companion[r] = a.point;
    std::fill(next.cache.begin() + (1 << r), next.cache.end(), 0);
    if (!test(next, unit, work, r + 3))
      return 0;
  }
  return 2;
}

#ifndef COVER_LIBRARY
int main(int argc, char **argv) {
  U a[23][3];
  for (auto &row : a)
    for (auto &x : row)
      if (!(std::cin >> x))
        return 1;
  Cut cuts[3];
  for (int i = 0; i < 3; i++)
    cuts[i].init(a, i);
  long long count[3] = {}, inside[10] = {};
  auto check = [&](U mask) {
    std::vector<Probe> q;
    for (auto &c : cuts) {
      auto b = c.basis(mask);
      if (b.rank == 9) {
        q.emplace_back(c, b);
        if (q.back().two_space.rank < 5)
          break;
      }
    }
    if (q.empty())
      return;
    auto &p = *std::min_element(
        q.begin(), q.end(), [](auto &a, auto &b) { return a.key() < b.key(); });
    inside[p.one_space.rank]++;
    int why = reason(p);
    count[why]++;
    if (!why)
      std::cout << "open " << mask << "\n";
  };
  if (argc > 1) {
    U m;
    while (std::cin >> m)
      check(m);
  } else {
    for (U m = (1u << 13) - 1; m < (1u << 23);) {
      check(m);
      U s = m & -m, t = m + s;
      m = t | (((m ^ t) >> 2) / s);
    }
  }
  std::cout << "stats " << count[1] << " " << count[2] << " " << probes << " "
            << planes;
  for (auto v : inside)
    std::cout << " " << v;
  std::cout << "\n";
}
#endif
#endif
