// If there are too many independent outer products for the quotient
// points, one line is forced. Adjoin its representative and use slack two.
#define NINE_LIBRARY
#include "../nine/windows.cpp"

struct FamilyTest {
  Cut &c;
  Basis b, in;
  std::vector<U> pairs;
  FamilyTest(Cut &cut, Basis space) : c(cut), b(space) {
    int n = 1;
    U w[256] = {};
    for (U v : b.pivot)
      if (v) {
        for (int j = 0; j < n; j++) {
          U x = w[j + n] = w[j] ^ v;
          int r = c.rank(x);
          if (r == 1)
            in.add(x);
          if (r == 2)
            pairs.push_back(x);
        }
        n *= 2;
      }
  }
  bool forced() const { return b.rank == 8 && in.rank < 4; }
  bool possible(long long &lines) {
    if (!forced())
      return true;
    std::vector<Matrix> piv;
    Cut next;
    next.cache.resize(512);
    Basis unit;
    for (U v : b.pivot)
      if (v) {
        Matrix a = reduce(c.matrix(v), piv);
        assert(a);
        next.companion[piv.size()] = c.matrix(v);
        piv.push_back(a);
        std::sort(piv.rbegin(), piv.rend());
      }
    for (int i = 0; i < 9; i++)
      unit.add(1u << i);
    std::map<Matrix, Family> f;
    for (U x : pairs)
      if (outside(in, x))
        catalogue(c.matrix(x), x, piv, f, in);
    Work work;
    for (auto &[key, a] : f) {
      next.companion[8] = a.point;
      std::fill(next.cache.begin() + 256, next.cache.end(), 0);
      lines++;
      if (!test(next, unit, work, 11))
        return true;
    }
    return false;
  }
};

#ifndef LINES_LIBRARY
int main(int argc, char **argv) {
  U a[23][3];
  for (auto &row : a)
    for (auto &x : row)
      if (!(std::cin >> x))
        return 1;
  Cut cuts[3];
  for (int i = 0; i < 3; i++)
    cuts[i].init(a, i);
  bool sample = std::stoi(argv[1]);
  long long trials = 0, lines = 0;
  std::map<int, int> sizes;
  auto process = [&](U mask) {
    Basis b[3];
    for (int i = 0; i < 3; i++) {
      b[i] = cuts[i].basis(mask);
      if (b[i].rank == 9)
        return;
    }
    std::vector<FamilyTest> options;
    for (int i = 0; i < 3; i++)
      if (b[i].rank == 8)
        options.emplace_back(cuts[i], b[i]);
    if (options.empty())
      return;
    trials++;
    int best = 0;
    for (int i = 1; i < int(options.size()); i++)
      if (std::make_pair(!options[i].forced(), options[i].pairs.size()) <
          std::make_pair(!options[best].forced(), options[best].pairs.size()))
        best = i;
    sizes[options[best].in.rank]++;
    if (sample) {
      int open = 0;
      for (auto &o : options)
        open += o.possible(lines);
      std::cout << "trial " << options.size() << " " << open << " "
                << options[best].forced() << "\n";
    } else if (options[best].possible(lines))
      std::cout << "open " << mask << " " << options[best].in.rank << "\n";
  };
  if (sample) {
    U m;
    while (std::cin >> m)
      process(m);
  } else {
    for (U m = (1u << 12) - 1; m < (1u << 23);) {
      process(m);
      U s = m & -m, t = m + s;
      m = t | (((m ^ t) >> 2) / s);
    }
  }
  for (auto &[u, n] : sizes)
    std::cout << "inside " << u << " " << n << "\n";
  std::cout << "work " << trials << " " << lines << "\n";
}
#endif
