// Lift a fixed quotient expression by independent preimages of its factors.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Term = array<int, 3>;
using T = vector<Term>;
using M = array<int, 9>;
M outer(const Term &t, int i) {
  M w{};
  for (int u = t[(i + 1) % 3]; u; u &= u - 1)
    w[__builtin_ctz(u)] = t[(i + 2) % 3];
  return w;
}
void add(M &z, const M &b) {
  for (int j = 0; j < 9; j++)
    z[j] ^= b[j];
}
T proj(T t, int i, int u) {
  for (auto &a : t)
    if (a[i] & (u & -u))
      a[i] ^= u;
  return t;
}
int split(M a, int i, int u, Term *parts) {
  int n = 0;
  for (int k = 0; k < 9; k++)
    if (a[k]) {
      int y = a[k], x = 0;
      for (int j = k; j < 9; j++)
        if (a[j] & (y & -y)) {
          a[j] ^= y;
          x |= 1 << j;
        }
      if (parts) {
        parts[n][i] = u;
        parts[n][(i + 1) % 3] = x;
        parts[n][(i + 2) % 3] = y;
      }
      n++;
    }
  return n;
}
#ifndef XXVI_NO_MAIN
int main() {
  T host(23);
  for (auto &t : host)
    for (auto &x : t)
      cin >> x;
  int m, i, u, j, w, n;
  while (cin >> m >> i >> u >> j >> w >> n) {
    T t, q(n);
    for (int l = 0; l < 23; l++)
      if (m >> l & 1)
        t.push_back(host[l]);
    for (auto &a : q)
      for (int &x : a)
        cin >> x;
    T p = proj(t, i, u);
    auto residual = [](const T &t, int i, int u) {
      M s{};
      for (auto &r : t)
        if (r[i] & (u & -u))
          add(s, outer(r, i));
      return s;
    };
    M a = residual(p, j, w), b = residual(t, i, u);
    T win;
    long long visits = 0;
    int best = 99, h[10] = {};
    M tab[16];
    for (int l = 0; l < n; l++)
      tab[l] = outer(q[l], j);
    for (int z = 0; z < (1 << n); z++) {
      if (z)
        add(a, tab[__builtin_ctz(z)]);
      Term parts[9];
      int r = split(a, j, w, parts);
      h[r]++;
      if (n + r > 14)
        continue;
      T v = q;
      for (int mask = z ^ (z >> 1); mask; mask &= mask - 1)
        v[__builtin_ctz(mask)][j] ^= w;
      v.insert(v.end(), parts, parts + r);
      M c = b, more[15];
      for (int l = 0; l < n + r; l++) {
        if (v[l][i] & (u & -u))
          add(c, outer(v[l], i));
        more[l] = outer(v[l], i);
      }
      for (int y = 0; y < (1 << (n + r)); y++) {
        if (y)
          add(c, more[__builtin_ctz(y)]);
        ++visits;
        int d = split(c, i, u, nullptr);
        if (n + r + d < best) {
          best = n + r + d;
          win = v;
          for (int mask = y ^ (y >> 1); mask; mask &= mask - 1)
            win[__builtin_ctz(mask)][i] ^= u;
          split(c, i, u, parts);
          win.insert(win.end(), parts, parts + d);
        }
      }
    }
    cout << m << " " << best << " " << visits;
    for (auto x : h)
      cout << " " << x;
    for (auto &r : win)
      for (auto x : r)
        cout << " " << x;
    cout << "\n";
  }
}

#endif
