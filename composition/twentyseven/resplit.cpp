// Compare independent quotient masks before paying for the mixed entry.
#define XXVI_NO_SPLITS_MAIN
#include "../twentysix/splits.cpp"
M slice(const T &t, int i, int u) {
  M s{};
  for (auto &a : t)
    if (a[i] & (u & -u))
      add(s, outer(a, i));
  return s;
}
int main() {
  T host(23);
  for (auto &a : host)
    for (auto &u : a)
      cin >> u;
  int m, i, u, j, w, n;
  while (cin >> m >> i >> u >> j >> w >> n) {
    assert(11 <= n && n <= 14);
    T t, q(n);
    for (int k = 0; k < 23; k++)
      if (m >> k & 1)
        t.push_back(host[k]);
    for (auto &e : q)
      for (auto &x : e)
        cin >> x;
    M a = slice(proj(t, i, u), j, w),
      b = slice(i == j ? t : proj(t, j, w), i, u);
    M ta[14], tb[14];
    for (int l = 0; l < n; l++) {
      assert(!(q[l][i] & (u & -u)) && !(q[l][j] & (w & -w)));
      ta[l] = outer(q[l], j);
      tb[l] = outer(q[l], i);
    }
    int k = 14 - n;
    vector<Entry> va, vb;
    for (int y = 0; y < 1 << n; y++) {
      if (y) {
        int l = __builtin_ctz(y);
        add(a, ta[l]);
        add(b, tb[l]);
      }
      int r = split(a, j, w, nullptr), s = split(b, i, u, nullptr);
      if (r <= k)
        va.push_back({a, y ^ (y >> 1), r});
      if (s <= k)
        vb.push_back({b, y ^ (y >> 1), s});
    }
    int e = 3 - i - j;
    int c = 0;
    if (i != j)
      for (auto &v : t)
        if ((v[i] & (u & -u)) && (v[j] & (w & -w)))
          c ^= v[e];
    T win;
    int tried = 0;
    for (auto &x : va)
      for (auto &y : vb) {
        T sol;
        if (i == j) {
          ++tried;
          if (!complete(x.a, y.a, k, i, u, w, sol))
            continue;
        } else {
          int r = x.rank + y.rank;
          if (r > k)
            continue;
          ++tried;
          int z = c;
          for (int m = x.choice & y.choice; m; m &= m - 1)
            z ^= q[__builtin_ctz(m)][e];
          Term p[4]{};
          split(x.a, j, w, p);
          split(y.a, i, u, p + x.rank);
          bool works = false;
          for (int l = 0; l < 1 << r; l++) {
            int h = z;
            for (int b = l; b; b &= b - 1)
              h ^= p[__builtin_ctz(b)][e];
            if (h && r == k)
              continue;
            for (int b = l; b; b &= b - 1) {
              int d = __builtin_ctz(b);
              if (d < x.rank)
                p[d][i] ^= u;
              else
                p[d][j] ^= w;
            }
            sol.assign(p, p + r);
            if (h) {
              Term v{};
              v[i] = u;
              v[j] = w;
              v[e] = h;
              sol.push_back(v);
            }
            works = true;
            break;
          }
          if (!works)
            continue;
        }
        if (win.empty()) {
          win = q;
          for (int h = 0; h < n; h++) {
            if (x.choice >> h & 1)
              win[h][j] ^= w;
            if (y.choice >> h & 1)
              win[h][i] ^= u;
          }
          win.insert(win.end(), sol.begin(), sol.end());
        }
      }
    cout << m << " " << va.size() << " " << vb.size() << " " << tried;
    for (auto &a : win)
      for (auto x : a)
        cout << " " << x;
    cout << "\n";
  }
}
