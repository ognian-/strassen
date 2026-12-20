// Ordered dyadic bounds for seven sections. Coefficients and remainders are
// integers.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <limits>
#include <vector>
using namespace std;
using I = long long;
using Z = __int128_t;
using Polynomial = array<I, 14>;
struct Pair {
  I d, u, k;
};
array<Pair, 7> types;
array<int, 7> labels;
vector<Pair> menu;
constexpr I scale = 64;
array<Polynomial, 64> low, high;
array<I, 64> mass;
Z pw[10];
long long nLow, nHigh;
int failed = 0;
array<int, 6> first;
Polynomial row(int axis, int mask) {
  Polynomial p = {1, -types[axis].d};
  for (int j = 0; j < 6; j++) {
    auto g = types[j + (axis == 0)];
    for (int i = 13; i >= 0; i--)
      if (mask >> j & 1)
        p[i] = i ? p[i - 1] : 0;
      else if (i)
        p[i] += g.u * p[i - 1] + (i > 1 ? g.d * p[i - 2] : 0);
  }
  return p;
}
bool lower(I t, I x, I y) {
  for (int i = 1; i <= 63; i++) {
    auto &r = low[i];
    Z q = ((Z(r[4]) * y + r[5] * scale) * x + r[6] * pw[2]);
    for (int j = 7; j < 14; j++) {
      // The remaining negative coefficients alone bound how much
      // this positive partial result can fall, since t>=1.
      if (q >= (Z(1) << 110))
        break;
      q = q * t + r[j] * pw[j - 4];
      if (q < 0)
        return false;
    }
  }
  return true;
}
bool upper(I t, I x, I y, I z, I w, I v) {
  Z value = 0;
  for (int i = 0; i < 63; i++) {
    auto &r = high[i];
    Z q = Z(r[0]) * v + r[1] * scale;
    q = q * v + r[2] * pw[2];
    q = q * w + r[3] * pw[3];
    q = q * z + r[4] * pw[4];
    q = q * y + r[5] * pw[5];
    q = q * x + r[6] * pw[6];
    q = q * t + r[7] * pw[7];
    if (!i || q > 0)
      value += q * mass[i];
    if (value > 0)
      return false;
  }
  return true;
}
bool visit(array<int, 6> q, int side) {
  auto [t, x, y, z, w, v] = q;
  if (t && lower(t, x, y)) {
    nLow++;
    return true;
  }
  if (upper(t + side, x + side, y + side, z + side, w + side, v + side)) {
    nHigh++;
    return true;
  }
  if (side == 1) {
    first = q;
    return false;
  }
  int d = side / 2;
  for (int mask = 0; mask < 64; mask++) {
    auto a = q;
    for (int j = 0; j < 6; j++)
      if (mask >> j & 1)
        a[j] += d;
    if (!is_sorted(a.rbegin(), a.rend()))
      continue;
    if (!visit(a, d))
      return false;
  }
  return true;
}
void solve() {
  if (types[0].d == types[6].d)
    return;
  for (int i = 0; i < 64; i++) {
    for (int k = 0; k < 2; k++) {
      if ((!k && !i) || (k && i == 63))
        continue;
      auto &r = k ? high[i] : low[i];
      r = row(k ? 6 : 0, i);
      for (int j = 0; j < 14; j++) {
        assert(abs(r[j]) < (I(1) << 35));
        if (!k && j == 7 && r[j] > 0)
          r[j] = 0;
        if ((j < 6 && r[j] < 0) || (j > 6 && r[j] > 0)) {
          cerr << "sign " << i << " " << j << " " << r[j] << endl;
          exit(4);
        }
      }
    }
    mass[i] = 1;
    for (int j = 0; j < 6; j++)
      if (i >> j & 1)
        mass[i] *= types[j].k;
  }
  nLow = nHigh = 0;
  if (!lower(128 * scale, 0, 0)) {
    cerr << "tail" << endl;
    exit(3);
  }
  bool ok = visit({}, 128 * scale);
  for (int i : labels)
    cout << i << " ";
  cout << nLow << " " << nHigh;
  if (!ok) {
    failed++;
    for (int i : first)
      cout << " " << i;
  }
  cout << "\n";
}
void gen(int i, int p) {
  if (i == 7)
    return solve();
  for (int j = p; j < int(menu.size()); j++) {
    types[i] = menu[j];
    labels[i] = j;
    gen(i + 1, j);
  }
}
int main() {
  pw[0] = 1;
  for (int i = 1; i < 10; i++)
    pw[i] = pw[i - 1] * scale;
  Pair a;
  while (cin >> a.d >> a.u >> a.k)
    menu.push_back(a);
  gen(0, 0);
  cerr << "open " << failed << "\n";
}
