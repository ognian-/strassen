#define XXI_NULLSPACE
#include <array>
// Pivot sparse centred price profiles over a prime field.
// Compress the active columns and store just one dense work row.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
constexpr long long p = 1000000007;
using Row = vector<pair<int, int>>;
int inverse(long long a) {
  long long b = 1;
  for (int k = p - 2; k; k >>= 1) {
    if (k & 1)
      b = b * a % p;
    a = a * a % p;
  }
  return b;
}
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<Row> inputs(n);
  vector<int> columns(1 << 18, -1);
  for (auto &r : inputs) {
    int m;
    cin >> m;
    for (int j = 0; j < m; j++) {
      int k;
      long long x;
      cin >> k >> x;
      assert(k >= 0 && k < int(columns.size()));
      columns[k] = 0;
      r.emplace_back(k, (x % p + p) % p);
    }
  }
  int width = 0;
  for (auto &c : columns)
    if (!c)
      c = width++;
  vector<Row> piv(width);
  vector<int> work(width);
  int rank = 0;
  vector<array<int, 3>> witness;
  int row = -1;
  for (auto &r : inputs) {
    ++row;
    if (r.empty())
      continue;
    int start = width;
    for (auto [k, x] : r) {
      int j = columns[k];
      work[j] = x;
      start = min(start, j);
    }
    for (int i = start; i < width; i++) {
      int c = work[i];
      if (!c)
        continue;
      if (piv[i].empty()) {
        long long inv = inverse(c);
        for (int j = i; j < width; j++)
          if (work[j]) {
            piv[i].emplace_back(j, inv * work[j] % p);
            work[j] = 0;
          }
        witness.push_back({row, i, c});
        rank++;
        break;
      }
      for (auto [j, x] : piv[i]) {
        long long v = work[j] + (p - c) * x;
        work[j] = v % p;
      }
    }
  }
  cout << rank << " " << width << endl;
#ifdef XXI_NULLSPACE
  // The unpivoted columns index a systematic basis of the right kernel.
  vector<int> key(width);
  for (int i = 0; i < int(columns.size()); ++i)
    if (columns[i] >= 0)
      key[columns[i]] = i;
  for (auto [r, i, c] : witness)
    cout << r << " " << key[i] << " " << c << endl;
  for (int h = 0; h < width; ++h)
    if (piv[h].empty()) {
      vector<int> z(width);
      z[h] = 1;
      for (int i = h - 1; i >= 0; --i)
        for (auto [j, x] : piv[i])
          if (j != i)
            z[i] = (z[i] + (p - x) * z[j]) % p;
      for (int i = 0; i <= h; ++i)
        if (z[i])
          cout << key[i] << " " << z[i] << " ";
      cout << "\n";
    }
#endif
}
