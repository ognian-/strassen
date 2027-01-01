// An affine fibre of the cubic moment map on a five-cube.
#include <bit>
#include <cstdint>
#include <iostream>
using namespace std;
using W = uint32_t;
W bit(int i) { return W(1) << i; }
W axis[5], linear[5][32], base[5], step[5], example[5];
int solutions;
void enumerate(int i, W one, W two) {
  if (i == 4) {
    W x = one ^ base[4];
    if (((x >> 16) ^ (x & 65535)) != 0 || !(one | two))
      return;
    step[4] = one;
    W live = one | two;
    W seen = bit(countr_zero(live));
    for (;;) {
      W before = seen;
      for (int j = 0; j < 5; j++) {
        W v = seen & step[j];
        seen |= ((v & axis[j]) >> bit(j)) | ((v & ~axis[j]) << bit(j));
      }
      if (seen == before)
        break;
    }
    if (seen == live && ++solutions == 1)
      for (int j = 0; j < 5; j++)
        example[j] = step[j];
    return;
  }
  for (W h : linear[i]) {
    W u = h ^ base[i];
    if (u & two)
      continue;
    step[i] = u;
    enumerate(i + 1, one ^ u, two | (one & u));
  }
}
int main() {
  for (int i = 0; i < 5; i++)
    for (int v = 0; v < 32; v++)
      if (v & bit(i))
        axis[i] |= bit(v);
  for (int i = 0; i < 5; i++)
    for (int a = 0; a < 32; a++) {
      W r = a & 1 ? ~W(0) : 0;
      int k = 1;
      for (int j = 0; j < 5; j++)
        if (i != j && (a & bit(k++)))
          r ^= axis[j];
      linear[i][a] = r;
    }
  while (cin >> base[0] >> base[1] >> base[2] >> base[3] >> base[4]) {
    solutions = 0;
    enumerate(0, 0, 0);
    cout << solutions;
    if (solutions)
      for (W v : example)
        cout << " " << v;
    cout << "\n";
  }
}
