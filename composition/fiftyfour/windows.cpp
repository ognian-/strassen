// Price the original fixed 32-point windows. Use 64-bit loop bounds
// throughout. Membership and count checks follow the original XXXI and
// XXII programs. Reuse the same tables across these finite windows.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Long = int64_t;
struct Trial {
  Long base;
  vector<int> columns;
  vector<pair<int, bool>> price;
  array<bool, 512> occupied{};
};
int main() {
  int n;
  Long hi;
  cin >> n >> hi;
  assert(n == 112 * 32 && hi > 0 && hi < 2600000000LL);
  vector<Trial> data(n);
  for (auto &row : data) {
    int len;
    cin >> row.base >> len;
    assert(len >= 16 && len <= 80 && row.base > hi && hi * hi > row.base + 511);
    row.columns.resize(len);
    for (auto &cell : row.columns) {
      cin >> cell;
      assert(cell > 0 && cell < 512 && cell % 2);
    }
  }
  {
    vector<bool> live(hi + 1, true);
    vector<uint32_t> primes;
    primes.reserve(130000000);
    for (Long k = 2; k <= hi; k++)
      if (live[k]) {
        primes.push_back(k);
        if (k * k <= hi)
          for (Long j = k * k; j <= hi; j += k)
            live[j] = false;
      }
#pragma omp parallel for num_threads(3) schedule(dynamic)
    for (int i = 0; i < n; i++) {
      auto &row = data[i];
      for (int c : row.columns) {
        auto x = row.base + c;
        bool hit = true;
        int visits = 0;
        for (Long p : primes) {
          if (p * p > x)
            break;
          ++visits;
          if (x % p == 0) {
            hit = false;
            break;
          }
        }
        row.price.emplace_back(visits, hit);
      }
    }
  }
  {
    vector<bool> composite(hi + 1);
    vector<uint32_t> primes;
    primes.reserve(130000000);
    for (Long k = 2; k <= hi; k++)
      if (!composite[k]) {
        primes.push_back(k);
        if (k <= hi / k)
          for (Long j = k * k; j <= hi; j += k)
            composite[j] = true;
      }
#pragma omp parallel for num_threads(3) schedule(dynamic)
    for (int i = 0; i < n; i++) {
      auto &row = data[i];
      for (Long p : primes) {
        if (p * p > row.base + 511)
          break;
        Long offset = p - row.base % p;
        for (Long j = offset; j <= 511; j += p)
          row.occupied[j] = true;
      }
    }
  }
  for (const auto &row : data) {
    for (int i = 1; i <= 511; i += 2)
      cout << !row.occupied[i];
    for (size_t j = 0; j < row.columns.size(); j++) {
      assert(row.occupied[row.columns[j]] != row.price[j].second);
      cout << " " << row.price[j].first;
    }
    cout << "\n";
  }
}
