// Labelled specifications on two old and four new vertices.  A zero
// position in base three is free, a one requires equality, a two inequality.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <map>
#include <numeric>
#include <utility>
#include <vector>
using namespace std;
int main() {
  int stride[14], L[14], R[14], m = 0, n = 1;
  for (int j = 2; j < 6; j++)
    for (int i = 0; i < j; i++) {
      stride[m] = n;
      L[m] = i;
      R[m] = j;
      n *= 3;
      m++;
    }
  vector<unsigned char> colour(n, 7);
  for (int t = 0; t < 6 * 6 * 6 * 6; t++) {
    int c[6] = {0, 1};
    int u = t;
    for (int j = 2; j < 6; j++) {
      c[j] = u % 6;
      u /= 6;
    }
    int mask = 0;
    for (int i = 0; i < m; i++)
      mask += stride[i] * (1 + (c[L[i]] != c[R[i]]));
    colour[mask] = min<int>(colour[mask], 1 + *max_element(c, c + 6));
  }
  for (int j = 0; j < m; j++)
    for (int b = 0; b < n; b += 3 * stride[j])
      for (int i = b; i < b + stride[j]; i++) {
        colour[i] = min(colour[i + stride[j]], colour[i + 2 * stride[j]]);
      }
  map<array<int, 4>, pair<int, int>> stat;
  for (int i = 0; i < n; i++) {
    int k = colour[i];
    int required = 0, equal = 0;
    bool minimal = true;
    for (int j = 0; j < m; j++)
      if (int x = i / stride[j] % 3) {
        required++;
        equal += x == 1;
        if (colour[i - x * stride[j]] >= k)
          minimal = false;
      }
    auto &v = stat[{k, required, equal, minimal}];
    if (!v.first)
      v.second = i;
    v.first++;
    if (k == 4 && minimal && required >= 9)
      printf("+ %d\n", i);
  }
  for (auto &[k, v] : stat)
    printf("= %d %d %d %d %d %d\n", k[0], k[1], k[2], k[3], v.first, v.second);
}
