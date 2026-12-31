// Distinct fixed coordinate probes. A bit is an edge of K7.
#include <algorithm>
#include <bit>
#include <cassert>
#include <iostream>

int main() {
  unsigned mask[105], sample[22][10] = {};
  int count[22][10] = {};
  for (auto &m : mask) {
    std::cin >> m;
    assert(m < 1u << 21 && std::popcount(m) == 9);
  }
  for (unsigned w = 0; w < 1u << 21; ++w) {
    int t = std::popcount(w), d = 9;
    for (unsigned m : mask) {
      int k = std::popcount(m & w);
      d = std::min({d, k, t - k});
      if (!d)
        break;
    }
    if (!count[t][d]++)
      sample[t][d] = w;
  }
  for (int t = 0; t <= 21; ++t)
    for (int h = 0; h <= 9; ++h)
      if (count[t][h])
        std::cout << t << ' ' << h << ' ' << count[t][h] << ' ' << sample[t][h]
                  << '\n';
}
