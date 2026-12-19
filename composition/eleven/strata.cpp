// Count every thirteen-slot window, including all three cut ranks.
#define COMPOSITION_WINDOW_LIBRARY
#include "../seven/windows.cpp"
#include <random>
int main(int argc, char **argv) {
  U a[23][3];
  for (auto &row : a)
    for (auto &x : row)
      if (!(std::cin >> x))
        return 1;
  Cut cuts[3];
  for (int i = 0; i < 3; i++)
    cuts[i].init(a, i);
  std::vector<U> bins[10];
  std::map<std::array<int, 3>, int> counts;
  for (U mask = (1u << 13) - 1; mask < (1u << 23);) {
    std::array<int, 3> ranks{};
    for (int i = 0; i < 3; i++)
      ranks[i] = cuts[i].basis(mask).rank;
    std::sort(ranks.begin(), ranks.end());
    counts[ranks]++;
    bins[ranks[2]].push_back(mask);
    U s = mask & -mask, t = mask + s;
    mask = t | (((mask ^ t) >> 2) / s);
  }
  for (auto &[r, n] : counts)
    std::cout << r[0] << r[1] << r[2] << " " << n << "\n";
  std::mt19937 rng(1101);
  for (auto &b : bins)
    if (!b.empty()) {
      auto m = std::min<size_t>(b.size(), std::stoul(argv[1]));
      std::cout << "pick";
      for (size_t i = 0; i < m; i++) {
        std::swap(b[i], b[i + rng() % (b.size() - i)]);
        std::cout << " " << b[i];
      }
      std::cout << "\n";
    }
}
