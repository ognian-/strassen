// Exact integer row elimination and strict-inequality certificates.
#include <algorithm>
#include <array>
#include <cassert>
#include <climits>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using P = vector<int>;
using LL = long long;
using Row = vector<LL>;
using Mat = vector<Row>;
using Perm = array<int, 64>;
int w(int x) { return __builtin_popcount(x); }
int n(unsigned x) { return __builtin_ctz(x); }
void p(P v) {
  for (int i : v)
    cout << i << ",";
  cout << " ";
}
P tr(P v, Perm &g) {
  for (auto &i : v)
    i = g[i];
  sort(v.begin(), v.end());
  return v;
}
int A[64][64];
void norm(Row &r) {
  LL d = 0;
  for (auto x : r)
    if (x)
      d = gcd(x, d);
  if (d > 1)
    for (auto &x : r)
      x /= d;
}
bool positive(Mat W, int unbounded) {
  auto obstruction = [unbounded](const Row &row) {
    return all_of(row.begin(), row.begin() + unbounded,
                  [](LL a) { return a == 0; }) &&
           *max_element(row.begin(), row.end()) <= 0;
  };
  while (!W.empty()) {
    int d = W[0].size(), k = 0;
    LL v = LLONG_MAX;
    for (auto &r : W)
      if (obstruction(r))
        return false;
    for (int i = 0; i < d; i++) {
      LL a = 0, b = 0;
      for (auto &r : W) {
        a += r[i] > 0;
        b += r[i] < 0;
      }
      if (a + b && a * b < v) {
        k = i;
        v = a * b;
      }
    }
    set<Row> R;
    for (auto &r : W) {
      if (!r[k])
        R.insert(r);
      if (r[k] > 0)
        for (auto &s : W)
          if (s[k] < 0) {
            Row z(d);
            for (int i = 0; i < d; i++)
              z[i] = s[i] * r[k] - s[k] * r[i];
            norm(z);
            if (obstruction(z))
              return false;
            R.insert(z);
          }
    }
    W.assign(R.begin(), R.end());
  }
  return true;
}
bool solve(Mat W, int f) {
  int d = W[0].size(), k = 0;
  Mat Y;
  P free;
  for (int i = 0; i < d; i++) {
    int j = k;
    while (j < W.size() && !W[j][i])
      j++;
    if (j == W.size()) {
      free.push_back(i);
      continue;
    }
    swap(W[k], W[j]);
    auto &r = W[k];
    if (r[i] < 0)
      for (auto &x : r)
        x = -x;
    for (int h = 0; h < W.size(); h++)
      if (h != k && W[h][i]) {
        auto &s = W[h];
        LL a = s[i];
        for (int c = 0; c < d; c++)
          s[c] = s[c] * r[i] - r[c] * a;
        norm(s);
        s[i] = 0;
      }
    k++;
  }
  int u = 0;
  for (int i = 0; i < d; i++) {
    Row t(free.size());
    if (auto it = find(free.begin(), free.end(), i); it != free.end())
      t[it - free.begin()] = 1;
    else {
      for (int j = 0; j < free.size(); j++)
        t[j] = -W[u][free[j]];
      u++;
    }
    if (i >= f) {
      if (t.empty())
        return false;
      Y.push_back(t);
    }
  }
  return !free.empty() &&
         positive(Y, lower_bound(free.begin(), free.end(), f) - free.begin());
}
int main() {
  vector<P> parts;
  set<P> H;
  vector<Perm> perms;
  P E;
  for (int i = 1; i < 64; i++) {
    if (w(i) == 2)
      E.push_back(i);
    for (int j = 1; j < 64; j++)
      A[i][j] = max(0, w(i & j) - 1);
  }
  for (int a : E)
    for (int b : E)
      for (int c : E) {
        P cc = {1, 2, 4, 8, 16, 32};
        for (int q : {a, b, c}) {
          int z = 0;
          erase_if(cc, [&](int i) {
            if (q & i) {
              z |= i;
              return true;
            }
            return false;
          });
          cc.push_back(z);
        }
        erase_if(cc, [](int i) { return w(i) == 1; });
        sort(cc.begin(), cc.end());
        H.insert(cc);
      }
  H.insert(P{});
  for (auto v : H)
    parts.push_back(v);
  assert(parts.size() == 171);
  set<int> cycles;
  P tau = {0, 1, 2, 3, 4, 5};
  do {
    int M = 0;
    for (int i = 0; i < 5; i++) {
      int e = (1 << tau[i]) | (1 << tau[(i + 1) % 5]);
      M |= 1 << (find(E.begin(), E.end(), e) - E.begin());
    }
    cycles.insert(M);
  } while (next_permutation(tau.begin(), tau.end()));
  assert(cycles.size() == 72);
  for (int mode = 0; mode < 6; mode++) {
    P perm = {0, 1, 2, 3, 4, 5};
    perms.clear();
    do {
      if ((mode == 1 || mode == 5) && perm[0] != 0)
        continue;
      if (mode > 1 && mode != 5 && (perm[0] != 0 || perm[1] != 1))
        continue;
      Perm g = {};
      for (int i = 1; i < 64; i++)
        g[i] = g[i & (i - 1)] | (1 << perm[n(i)]);
      perms.push_back(g);
    } while (next_permutation(perm.begin(), perm.end()));
    int total = 0, pass = 0;
    for (auto X : parts)
      for (auto Y : parts) {
        vector<Perm> G;
        bool ok = true;
        for (auto &g : perms) {
          auto x = tr(X, g), y = tr(Y, g);
          if (pair(x, y) < pair(X, Y)) {
            ok = false;
            break;
          }
          if (x == X && y == Y)
            G.push_back(g);
        }
        if (!ok)
          continue;
        Row common, D;
        for (int h = 1; h < 64; h++)
          if (w(h) >= 2) {
            auto in = [&](P V) {
              for (auto i : V)
                if ((h & i) == h)
                  return 1;
              return 0;
            };
            bool l = in(X), r = in(Y);
            if (l && r)
              common.push_back(h);
            else if (l || r)
              D.push_back(l ? -h : h);
          }
        Mat R;
        for (int j = 0; j < 30; j++) {
          int i = j < 15 ? 63 ^ E[j] : E[j - 15];
          Row q;
          for (auto u : common)
            q.push_back(A[i][u]);
          if (mode >= 1)
            q.push_back(i & 1);
          if (mode > 1 && mode != 5)
            q.push_back((mode == 3 ? -1 : 1) * ((i >> 1) & 1));
          if (mode >= 4)
            q.push_back(1 - w(i));
          for (auto u : D)
            q.push_back(u < 0 ? -A[i][-u] : A[i][u]);
          R.push_back(q);
        }
        for (int i = 0; i < 15; i++)
          for (int j = i; j < 15; j++) {
            bool valid = true;
            for (auto &g : G) {
              int u = g[E[i]], v = g[E[j]];
              if (pair(min(u, v), max(u, v)) < pair(E[i], E[j])) {
                valid = false;
                break;
              }
            }
            if (!valid)
              continue;
            total++;
            Mat W;
            for (int h = 0; h < 15; h++)
              if (h != i && h != j)
                W.push_back(R[h]);
            int f = common.size() + 2 * (mode == 4) + (mode == 5);
            if (solve(W, f)) {
              pass++;
              auto write = [&](P v) {
                for (int q : v)
                  cout << q << ",";
                cout << "0 ";
              };
              cout << mode << " ";
              write(X);
              write(Y);
              cout << E[i] << " " << E[j];
              if (mode >= 2) {
                auto walk = [&](auto &self, int k, int mask,
                                Mat &test) -> void {
                  cout << " " << mask;
                  if (w(mask) >= 3)
                    return;
                  for (int r = k; r < 15; r++) {
                    test.push_back(R[15 + r]);
                    if (solve(test, f))
                      self(self, r + 1, mask | (1 << r), test);
                    test.pop_back();
                  }
                };
                walk(walk, 0, 0, W);
                for (int mask : cycles) {
                  auto test = W;
                  for (int i = 0; i < 15; i++)
                    if (mask >> i & 1)
                      test.push_back(R[15 + i]);
                  if (solve(test, f))
                    cout << " " << mask;
                }
              }
              cout << "\n";
            }
          }
      }
    cout << "# " << mode << " " << total << " " << pass << "\n";
  }
}
