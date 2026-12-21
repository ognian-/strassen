// Ordered dyadic bounds for nine sections. Coefficients and remainders are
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
using Polynomial = array<I, 18>;
struct Pair {
  I d, u, k;
};
array<Pair, 9> types;
array<int, 9> labels;
vector<Pair> menu;
constexpr I scale = 32;
array<Polynomial, 256> low, high;
array<I, 256> mass;
Z pw[13];
long long nLow, nHigh;
int failed = 0;
array<int, 7> first;
Polynomial row(int axis, int mask) {
  Polynomial p = {1, -types[axis].d};
  for (int j = 0; j < 8; j++) {
    auto g = types[j + (axis == 0)];
    for (int i = 17; i >= 0; i--)
      if (mask >> j & 1)
        p[i] = i ? p[i - 1] : 0;
      else if (i)
        p[i] += g.u * p[i - 1] + (i > 1 ? g.d * p[i - 2] : 0);
  }
  return p;
}
bool lower(I t, I x, I y, I z) {
  for (int i = 1; i <= 255; i++) {
    auto &r = low[i];
    Z q =
        (((Z(r[5]) * z + r[6] * scale) * y + r[7] * pw[2]) * x + r[8] * pw[3]);
    for (int j = 9; j < 18; j++) {
      // The remaining negative coefficients alone bound how much
      // this positive partial result can fall, since t>=1.
      if (q >= (Z(1) << 113))
        break;
      q = q * t + r[j] * pw[j - 5];
      if (q < 0)
        return false;
    }
  }
  return true;
}
bool upper(I t, I x, I y, I z, I w, I v, I u) {
  Z value = 0;
  for (int i = 0; i < 255; i++) {
    auto &r = high[i];
    Z q = Z(r[0]) * u + r[1] * scale;
    q = q * u + r[2] * pw[2];
    q = q * u + r[3] * pw[3];
    q = q * v + r[4] * pw[4];
    q = q * w + r[5] * pw[5];
    q = q * z + r[6] * pw[6];
    q = q * y + r[7] * pw[7];
    q = q * x + r[8] * pw[8];
    q = q * t + (t == 128 * scale ? 0 : r[9] * pw[9]);
    if (!i || q > 0)
      value += q * mass[i];
    if (value > 0)
      return false;
  }
  return true;
}
bool visit(array<int, 7> q, int side) {
  auto [t, x, y, z, w, v, u] = q;
  if (t && lower(t, x, y, z)) {
    nLow++;
    return true;
  }
  if (upper(t + side, x + side, y + side, z + side, w + side, v + side,
            u + side)) {
    nHigh++;
    return true;
  }
  if (side == 1) {
    first = q;
    return false;
  }
  int d = side / 2;
  for (int mask = 0; mask < 128; mask++) {
    auto a = q;
    for (int j = 0; j < 7; j++)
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
  if (types[0].d == types[8].d)
    return;
  for (int i = 0; i < 256; i++) {
    for (int k = 0; k < 2; k++) {
      if ((!k && !i) || (k && i == 255))
        continue;
      auto &r = k ? high[i] : low[i];
      r = row(k ? 8 : 0, i);
      for (int j = 0; j < 18; j++) {
        assert(abs(r[j]) < (I(1) << 45));
        if (k && j == 7 && r[j] < 0)
          r[j] = 0;
        if (!k && j == 9 && r[j] > 0)
          r[j] = 0;
        if ((j < 8 && r[j] < 0) || (j > 8 && r[j] > 0)) {
          cerr << "sign " << i << " " << j << " " << r[j] << endl;
          exit(4);
        }
      }
    }
    mass[i] = 1;
    for (int j = 0; j < 8; j++)
      if (i >> j & 1)
        mass[i] *= types[j].k;
  }
  nLow = nHigh = 0;
  if (!lower(128 * scale, 128 * scale, 0, 0)) {
    for (auto j : labels)
      cerr << j << " ";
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
  if (i == 9)
    return solve();
  for (int j = p; j < int(menu.size()); j++) {
    types[i] = menu[j];
    labels[i] = j;
    gen(i + 1, j);
  }
}
int main() {
  pw[0] = 1;
  for (int i = 1; i < 13; i++)
    pw[i] = pw[i - 1] * scale;
  Pair a;
  while (cin >> a.d >> a.u >> a.k)
    menu.push_back(a);
  gen(0, 0);
  cerr << "open " << failed << "\n";
}
