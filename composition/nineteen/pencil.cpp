// Two fixed factors with arbitrary partners. The commuting product gives
// a kernel of dimension one. Certify the reverse inequality by a minor.
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <thread>
#include <vector>
using namespace std;
constexpr int prime = 10007;
int inverses[prime];
struct Image {
  int col[6][13] = {};
};
int rank_mod(const Image &a, const Image &b, int stop) {
  int piv[13][13] = {};
  int rank = 0;
  for (int i = 0; i < (stop == 6 ? 6 : 12); i++) {
    long long z[13] = {};
    for (int k = 0; k < 13; k++)
      z[k] = (i < 6 ? a.col[i][k] : b.col[i - 6][k]) + prime;
    for (int k = 0; k < 13; k++) {
      int r = z[k] % prime;
      if (!r)
        continue;
      if (!piv[k][k]) {
        rank++;
        for (int l = k; l < 13; l++)
          piv[k][l] = prime - (z[l] % prime) * inverses[r] % prime;
        break;
      }
      for (int l = k + 1; l < 13; l++)
        z[l] += r * piv[k][l];
    }
    if (rank >= stop)
      break;
  }
  return rank;
}
#ifndef PENCIL_RADIX
#define PENCIL_RADIX 5
#endif
int main() {
  constexpr int q = PENCIL_RADIX;
  vector<int> codes;
  int a[13][6][6];
  for (int i = 1; i < prime; i++) {
    inverses[i] =
        i == 1
            ? 1
            : prime - int((long long)(prime / i) * inverses[prime % i] % prime);
    assert(i * inverses[i] % prime == 1);
  }
  for (auto &row : a)
    for (int j = 0; j < 6; j++)
      for (int k = j; k < 6; k++) {
        cin >> row[j][k];
        row[k][j] = row[j][k];
      }
  vector<Image> images;
  for (int m = 1; m < q * q * q * q * q * q; m++) {
    int t[6], g = 0;
    for (int j = 0, v = m; j < 6; j++, v /= q)
      g = gcd(g, t[j] = v % q);
    if (g != 1)
      continue;
    Image b;
    for (int i = 0; i < 6; i++)
      for (int j = 0; j < 13; j++) {
        for (int k = 0; k < 6; k++)
          b.col[i][j] += a[j][i][k] * t[k];
        assert(abs(b.col[i][j]) < prime);
      }
    assert(rank_mod(b, b, 6) == 6);
    images.push_back(b);
    codes.push_back(m);
  }
  vector<thread> pool;
  vector<vector<int>> drops(images.size());
  vector<int> counts(images.size());
  for (int h = 0; h < 8; h++)
    pool.emplace_back([&, h] {
      for (int i = h; i < int(images.size()); i += 8)
        for (int j = 0; j < i; j++)
          if (rank_mod(images[i], images[j], 11) == 11)
            counts[i]++;
          else
            drops[i].push_back(j);
    });
  for (auto &worker : pool)
    worker.join();
  for (size_t i = 0; i < drops.size(); ++i)
    for (int j : drops[i])
      cout << codes[i] << " " << codes[j] << "\n";
  cout << images.size() << " " << accumulate(counts.begin(), counts.end(), 0)
       << "\n";
}
