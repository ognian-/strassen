// Compare exact observations on the integer box. Any two equal observations
// have equal word images. Check every equal-word group by full product weights.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Row = array<int, 6>;
using Word = uint64_t;
struct Hit {
  Word word;
  int i, j;
};
int main() {
  Word z[6][6] = {};
  for (int i = 0; i < 6; i++)
    for (int j = i; j < 6; j++) {
      cin >> z[i][j];
      z[j][i] = z[i][j];
    }
  vector<Row> a(4096);
  vector<Hit> hits;
  hits.reserve(4095 * 2048);
  for (int i = 1; i < 4096; i++) {
    Word v[6] = {};
    for (int k = 0; k < 6; k++) {
      a[i][k] = (i >> (2 * k)) & 3;
      for (int l = 0; l < 6; l++)
        v[l] += a[i][k] * z[k][l];
    }
    for (int j = 1; j <= i; j++) {
      Word w = 0;
      for (int k = 0; k < 6; k++)
        w += v[k] * a[j][k];
      hits.push_back({w, i, j});
    }
  }
  sort(hits.begin(), hits.end(),
       [](auto &a, auto &b) { return a.word < b.word; });
  auto coeff = [&](Hit h, int i, int j) {
    return a[h.i][i] * a[h.j][j] + a[h.i][j] * a[h.j][i];
  };
  int groups = 1;
  for (size_t h = 1; h < hits.size(); h++) {
    if (hits[h].word != hits[h - 1].word) {
      groups++;
      continue;
    }
    for (int i = 0; i < 6; i++)
      for (int j = 0; j <= i; j++)
        if (coeff(hits[h], i, j) != coeff(hits[h - 1], i, j))
          return 2;
  }
  cout << hits.size() << " " << groups << "\n";
}
