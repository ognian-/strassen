// Exhaust all phases on the ordered strip d=20 through -20. A fresh
// cycle needs only its first entry and the first unused copy of its length.
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using u = uint64_t;
struct Fit {
  int n, C;
  u clash[64][64][64];
  u live[64];
  u orbit[64];

  long long cap;
  vector<int> shifts[64][64];

  void read() {
    int nE;
    cin >> n >> nE;
    assert(n == 41);
    for (int j = 0; j < nE; j++) {
      int i, o, d;
      cin >> i >> o >> d;
      assert(i >= 0 && i < n && o >= i && o < n && o - i <= 16);

      shifts[i][o].push_back(d);
    }
  }
  void reset(vector<int> X) {
    C = 0;
    cap = 0;
    u next = 0;
    for (int w : X)
      C += w;
    for (int q = 0; q < n; q++)
      live[q] = (1ULL << C) - 1;
    int idx = 0;
    for (int b = 0; b < (int)X.size(); b++) {
      int m = X[b];
      for (int p = 0; p < m; p++) {
        int t = p + idx;
        orbit[t] = ((1ULL << m) - 1) << idx;
        if (b + 1 < (int)X.size() && X[b + 1] == m)
          orbit[t] |= 1ULL << (idx + m);
        for (int i = 0; i < n; i++) {
          for (int d : shifts[i][i])
            if (d % m == 0)
              live[i] &= ~(1ULL << t);
          for (int j = i + 1; j < min(i + 17, n); j++) {
            u block = 0;
            for (int d : shifts[i][j])
              block |= 1ULL << (idx + (p - d + 32 * m) % m);
            clash[i][j][t] = block;
          }
        }
      }
      if (!b || X[b - 1] != m)
        next |= 1ULL << idx;
      idx += m;
    }
    assert(idx == 40);
    bool ok = rec(0, next);
    cout << cap << " " << ok << '\n';
  }
  bool rec(int i, u next) {
    cap++;
    if (i == n)
      return true;
    u old[64];
    int b = min(n, i + 17);
    for (int j = i + 1; j < b; j++)
      old[j] = live[j];
    u T = live[i] & next;
    while (T) {
      int p = countr_zero(T);
      T &= T - 1;
      bool ok = true;
      for (int j = i + 1; j < b; j++) {
        live[j] = old[j] & ~clash[i][j][p];
        ok = ok && live[j];
      }
      if (ok && rec(i + 1, next | orbit[p]))
        return true;
    }
    for (int j = i + 1; j < b; j++)
      live[j] = old[j];
    return false;
  }
};
int main() {
  Fit *S = new Fit;
  S->read();
  int k;
  while (cin >> k) {
    vector<int> X(k);
    for (int &x : X)
      cin >> x;
    S->reset(X);
  }
  delete S;
}
