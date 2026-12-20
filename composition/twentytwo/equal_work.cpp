// Count actual divisions per ordered candidate, independent of the Python trial
// loop.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
#include <vector>
int main() {
  using L = long long;
  L x;
  std::vector<L> data;
  while (std::cin >> x)
    data.push_back(x);
  int hi = 1 + int(std::sqrt(*std::max_element(data.begin(), data.end())));
  std::vector<bool> live(hi + 1, true);
  std::vector<int> primes;
  for (int k = 2; k <= hi; k++)
    if (live[k]) {
      primes.push_back(k);
      if (L(k) * k <= hi)
        for (int j = k * k; j <= hi; j += k)
          live[j] = false;
    }
  for (auto x : data) {
    int work = 0;
    bool prime = true;
    for (auto p : primes) {
      if (L(p) * p > x)
        break;
      ++work;
      if (x % p == 0) {
        prime = false;
        break;
      }
    }
    std::cout << work << " " << prime << "\n";
  }
}
