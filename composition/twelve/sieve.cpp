// Count a cheap necessary condition across the full population. Do not
// infer a repeated quotient label at slack four or five.
#define FAST_LIBRARY
#include "../eleven/fast.cpp"

struct Census : Survey {
  int inspect(U mask, int &r) {
    for (int i = 0; i < 3; i++) {
      b[i] = c[i].basis(mask);
      r = std::max(r, ranks[i] = b[i].rank);
    }
    int inside = 0;
    for (int k = 0; k < 3; k++) {
      Probe q(c[k], b[k]);
      int u = q.one_space.rank;
      inside = std::max(inside, u);
      if (u + r >= 11 && !quotient(q, mask, 0, 13))
        return -1;
    }
    return inside;
  }
};
int main() {
  Census s;
  for (auto &row : s.a)
    for (auto &x : row)
      if (!(std::cin >> x))
        return 1;
  for (int i = 0; i < 3; i++)
    s.c[i].init(s.a, i);
  U m;
  std::map<U, bool> sample;
  while (std::cin >> m)
    sample[m] = true;
  std::map<std::pair<int, int>, std::pair<long long, U>> bins;
  for (U mask = (1u << 14) - 1; mask < (1u << 23);) {
    int r = 0;
    int u = s.inspect(mask, r);
    auto &v = bins[{r, u}];
    if (!v.first++)
      v.second = mask;
    if (sample.count(mask))
      std::cout << "pick " << mask << " " << r << " " << u << "\n";
    U step = mask & -mask, t = mask + step;
    mask = t | (((mask ^ t) >> 2) / step);
  }
  for (auto &[key, v] : bins)
    std::cout << "bin " << key.first << " " << key.second << " " << v.first
              << " " << v.second << "\n";
  std::cout << "tests " << s.tests << "\n";
}
