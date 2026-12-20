// Residual tensor on a two-dimensional kernel, with at most three terms.
#define XXVI_NO_MAIN
#include "direct.cpp"
#include <algorithm>
struct Entry {
  M a;
  int choice, rank;
};
bool complete(M a, M b, int k, int i, int u, int w, T &sol) {
  M c = a;
  add(c, b);
  M v[] = {a, b, c};
  int r[] = {split(a, i, w, nullptr), split(b, i, u, nullptr),
             split(c, i, u ^ w, nullptr)};
  if (*max_element(r, r + 3) > k)
    return false;
  Term t[9];
  auto push = [&](M a, int x) {
    int n = split(a, i, x, t);
    sol.insert(sol.end(), t, t + n);
  };
  for (int j = 0; j < 3; j++) {
    int x = (j + 1) % 3, y = (j + 2) % 3;
    if (r[x] + r[y] > k)
      continue;
    int vectors[][3] = {{0, u ^ w, w}, {u ^ w, 0, u}, {w, u, 0}};
    push(v[x], vectors[j][x]);
    push(v[y], vectors[j][y]);
    return true;
  }
  if (k != 3 || min_element(r, r + 3)[0] != 2 || max_element(r, r + 3)[0] != 2)
    return false;
  // The shared rank-one piece has both factors in the respective spans of A.
  split(a, i, w, t);
  int x = (i + 1) % 3, y = (i + 2) % 3;
  for (int h = 1; h <= 3; h++)
    for (int l = 1; l <= 3; l++) {
      Term v{};
      v[i] = u ^ w;
      for (int z = 0; z < 2; z++) {
        if (h >> z & 1)
          v[x] ^= t[z][x];
        if (l >> z & 1)
          v[y] ^= t[z][y];
      }
      M f = outer(v, i), s = a, r = b;
      add(s, f);
      add(r, f);
      if (split(s, i, u, nullptr) == 1 && split(r, i, u, nullptr) == 1) {
        sol.push_back(v);
        push(s, w);
        push(r, u);
        return true;
      }
    }
  return false;
}
#ifndef XXVI_NO_SPLITS_MAIN
int main() {
  T host(23);
  for (auto &t : host)
    for (auto &x : t)
      cin >> x;
  int m, i, u, j, w, n;
  while (cin >> m >> i >> u >> j >> w >> n) {
    assert(i == j && !(w & (u & -u)) && n >= 11 && n <= 14);
    T t, q(n);
    for (int l = 0; l < 23; l++)
      if (m >> l & 1)
        t.push_back(host[l]);
    for (auto &a : q)
      for (auto &x : a)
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
    vector<Entry> va, vb;
    M tab[14];
    for (int z = 0; z < n; z++) {
      assert(!(q[z][i] & ((u & -u) | (w & -w))));
      tab[z] = outer(q[z], i);
    }
    for (int z = 0; z < (1 << n); z++) {
      if (z) {
        add(a, tab[__builtin_ctz(z)]);
        add(b, tab[__builtin_ctz(z)]);
      }
      int ra = split(a, i, w, nullptr), rb = split(b, i, u, nullptr);
      if (ra <= 14 - n)
        va.push_back({a, z ^ (z >> 1), ra});
      if (rb <= 14 - n)
        vb.push_back({b, z ^ (z >> 1), rb});
    }
    int count = 0;
    T win;
    for (auto &s : va)
      for (auto &r : vb) {
        T sol;
        if (complete(s.a, r.a, 14 - n, i, u, w, sol)) {
          count++;
          if (win.empty()) {
            win = q;
            for (int l = 0; l < n; l++) {
              if (s.choice >> l & 1)
                win[l][i] ^= w;
              if (r.choice >> l & 1)
                win[l][i] ^= u;
            }
            win.insert(win.end(), sol.begin(), sol.end());
          }
        }
      }
    cout << m << " " << n << " " << va.size() << " " << vb.size() << " "
         << count;
    for (auto &r : win)
      for (auto x : r)
        cout << " " << x;
    cout << "\n";
  }
}
#endif
