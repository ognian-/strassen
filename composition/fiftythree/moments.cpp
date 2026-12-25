// Exact simultaneous constraints for usable column pairs in the three
// signatures.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
#ifndef WIDTH
#define WIDTH 18
#endif
constexpr int N = WIDTH;
#ifndef PAIR_LIFT
using RInt = long long;
#else
using RInt = __int128_t;
#endif
using Row = array<RInt, N>;
struct Space {
  Row a[N]{};
  int rank = 0;
  bool add(Row v) {
    int p = -1;
    for (int i = 0; i < N; i++) {
      if (!v[i])
        continue;
      if (!a[i][i]) {
        if (p < 0)
          p = i;
        continue;
      }
      auto c = v[i], d = a[i][i];
      RInt g = 0;
      for (int j = 0; j < N; j++) {
        v[j] = v[j] * d - a[i][j] * c;
        g = gcd(g, v[j]);
      }
      if (g > 1)
        for (auto &x : v)
          x /= g;
    }
    if (p < 0)
      return false;
    RInt g = 0;
    for (auto x : v)
      g = gcd(g, x);
    if (v[p] < 0)
      g = -g;
    for (auto &x : v)
      x /= g;
    for (int i = 0; i < N; i++)
      if (auto h = a[i][p]) {
        g = 0;
        for (int j = 0; j < N; j++) {
          a[i][j] = v[p] * a[i][j] - v[j] * h;
          g = gcd(g, a[i][j]);
        }
        if (g > 1)
          for (auto &x : a[i])
            x /= g;
      }
    a[p] = v;
    rank++;
    return true;
  }
  bool zero(int k) const {
    if (!a[k][k])
      return false;
    for (int i = 0; i < N; i++)
      if (i != k && a[k][i])
        return false;
    return true;
  }
  bool span(Row v) const {
    auto b = *this;
    return !b.add(v);
  }
};

#ifndef PAIR_LIFT
using Tests = vector<Row>;
using Bad = vector<Tests>;
struct Edge {
  Tests eq;
  Bad nonzero;
  bool ok;
};
Edge E[16][16];
Tests readsys(int n) {
  Tests u(n);
  for (auto &a : u) {
    int k = 0;
    cin >> k;
    while (k--) {
      int j;
      cin >> j;
      cin >> a[j];
    }
  }
  return u;
}
Tests readsys() {
  int n;
  cin >> n;
  return readsys(n);
}
Bad readbad() {
  int n;
  cin >> n;
  Bad b;
  while (n--)
    b.push_back(readsys());
  return b;
}
int nz, ns, NA, unused, cap;
int label[16];
bool reject(const Space &A, const Bad &B) {
  for (auto &group : B) {
    bool zero = true;
    for (auto &v : group)
      if (!A.span(v)) {
        zero = false;
        break;
      }
    if (zero)
      return true;
  }
  return false;
}
Bad permanent;
long long visits = 0, passed = 0;
long long hist[N + 1];
int L[8], last, forbid;
bool bad(const Space &A) {
  for (int k = 0; k < nz; k++)
    if (A.zero(k))
      return true;
  return reject(A, permanent);
}
void solve(int mask, int extra, int rem, const Space &A) {
  visits++;
  if (!rem) {
    for (int j = 0; j < last; j++)
      if (reject(A, E[L[j] / 16][L[j] % 16].nonzero))
        return;
    if (++passed <= cap) {
      cout << "+ " << (mask | extra) << " " << A.rank;
      for (int j = 0; j < last; j++)
        cout << " " << L[j];
      cout << "\n";
    }
    hist[A.rank]++;
    return;
  }
  int x = countr_zero(unsigned(mask));
  mask ^= 1 << x;
  if (popcount(unsigned(mask)) >= 2 * rem)
    solve(mask, extra | (1 << x), rem, A);
  int seen = 0;
  for (int m = mask; m; m &= m - 1) {
    int y = countr_zero(unsigned(m));
    if ((seen >> label[y] & 1) || !E[x][y].ok)
      continue;
    seen |= 1 << label[y];
    Space b = A;
    for (auto &v : E[x][y].eq)
      b.add(v);
    if (bad(b) || reject(b, E[x][y].nonzero))
      continue;
    L[last++] = 16 * x + y;
    solve(mask ^ (1 << y), extra, rem - 1, b);
    --last;
  }
}
int main() {
  int rem;
  while (cin >> ns >> rem >> nz >> cap) {
    assert(ns <= 16 && nz <= N);
    Space A;
    for (int i = 0; i < ns; i++)
      cin >> label[i];
    for (auto &v : readsys())
      A.add(v);
    permanent = readbad();
    for (int i = 0; i < ns; i++) {
      for (int j = i + 1; j < ns; j++) {
        auto &e = E[i][j];
        cin >> e.ok;
        if (e.ok) {
          e.eq = readsys();
          e.nonzero = readbad();
        }
      }
    }
    assert(cin);
    visits = passed = 0;
    fill(hist, hist + N + 1, 0);
    if (!bad(A))
      solve((1 << ns) - 1, 0, rem, A);
    cout << "= " << visits << " " << passed;
    for (int i = 0; i <= N; i++)
      if (hist[i])
        cout << " " << i << ":" << hist[i];
    cout << endl;
  }
  return 0;
}
#endif
