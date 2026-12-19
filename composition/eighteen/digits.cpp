// Unit elimination modulo eight. Divide the even residual rows at each level.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Wide = __uint128_t;
using Vec = array<unsigned char, 24>;
using Rows = vector<Vec>;
struct Type {
  Rows rows;
  uint64_t count;
  int first;
};
int arrival(const Rows &a, const Rows &b, const Rows &c, unsigned target) {
  Vec pivot[21], pool[96];
  unsigned used = 0;
  int n = 0;
  for (auto rows : {&a, &b, &c})
    for (auto v : *rows)
      pool[n++] = v;
  for (int k = 1; k <= 3; k++) {
    int m = 0;
    for (int i = 0; i < n; i++) {
      Vec v = pool[i];
      bool placed = false;
      for (int j = 0; j < 21; j++) {
        if (!(v[j] & 1))
          continue;
        if (used >> j & 1) {
          for (int t = 0; t < 24; t++)
            v[t] -= pivot[j][t];
        } else {
          pivot[j] = v;
          used |= 1u << j;
          placed = true;
          break;
        }
      }
      if (!placed) {
        int nz = 0;
        for (auto &x : v) {
          x = (x & 7) >> 1;
          nz |= x;
        }
        if (nz)
          pool[m++] = v;
      }
    }
    for (int j = 0; j < 21; j++)
      if ((used & target) >> j & 1) {
        for (int t = j; t < 21; t++)
          target ^= unsigned(pivot[j][t] & 1) << t;
      }
    if (!target)
      return k;
    if (!m)
      return 4;
    n = m;
  }
  return 4;
}
void print(Wide a) {
  if (a >= 10)
    print(a / 10);
  cout << int(a % 10);
}
int main() {
  int N;
  unsigned f;
  cin >> N >> f;
  vector<Type> groups(N);
  for (auto &g : groups) {
    int n;
    cin >> g.count >> g.first >> n;
    assert(n <= 32);
    g.rows.resize(n);
    for (auto &v : g.rows)
      for (int j = 0; j < 21; j++) {
        int x;
        cin >> x;
        v[j] = x;
      }
  }
  vector<string> d(N);
  for (auto &row : d)
    cin >> row;
  Wide total[5][5] = {};
  int example[5][5][3] = {};
  long long cases = 0, solved = 0;
  for (int i = 0; i < N; i++)
    for (int j = 0; j <= i; j++)
      for (int k = 0; k <= j; k++) {
        Wide a = groups[i].count, b = groups[j].count, c = groups[k].count;
        Wide w = i == k   ? (a >= 3 ? a * (a - 1) * (a - 2) / 6 : 0)
                 : i == j ? a * (a - 1) / 2 * c
                 : j == k ? b * (b - 1) / 2 * a
                          : a * b * c;
        if (!w)
          continue;
        cases++;
        int t = min({d[i][j], d[i][k], d[j][k]}) - '0', r = t;
        if (t > 1 && i != j && j != k) {
          solved++;
          r = arrival(groups[i].rows, groups[j].rows, groups[k].rows, f);
        }
        assert(r <= t);
        if (r < t && !total[t][r]) {
          int x = 0;
          for (int h : {k, j, i})
            example[t][r][x++] = groups[h].first;
        }
        total[t][r] += w;
      }
  cout << cases << " " << solved << "\n";
  for (int i = 1; i <= 4; i++)
    for (int j = 1; j <= i; j++) {
      cout << i << " " << j << " ";
      print(total[i][j]);
      for (int b : example[i][j])
        cout << " " << b;
      cout << "\n";
    }
}
