#include <array>
#include <cassert>
#include <functional>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;
using B = array<int, 16>;
bool ins(B &b, int x) {
  while (x) {
    int i = 31 - __builtin_clz(x);
    if (b[i])
      x ^= b[i];
    else {
      b[i] = x;
      return true;
    }
  }
  return false;
}
int red(B b, int x) {
  for (int i = 15; i >= 0; i--)
    if ((x >> i) & 1)
      x ^= b[i];
  return x;
}
int X(int i, int j) {
  int x = 0;
  for (int e = 0; e < 4; e++)
    if ((i >> e) & 1)
      x ^= j << (4 * e);
  return x;
}
// Rank r covers of four binary short slices. At k=3 or 4 and z>0
// only two extra quotient directions can be needed.
bool enough(const array<int, 4> &V, int r) {
  B b{};
  int d = 0;
  for (int f : V)
    d += ins(b, f);
  if (d > r)
    return false;
  assert(d >= r - 2);
  if (d == r) {
    static auto member = [] {
      array<bool, 65536> M{};
      for (int i = 1; i < 16; ++i)
        for (int j = 1; j < 16; ++j)
          M[X(i, j)] = true;
      return M;
    }();
    B C{};
    int h = 0;
    for (int k = 1; k < 16; k++) {
      int a = 0;
      for (int j = 0; j < 4; j++)
        if (k >> j & 1)
          a ^= V[j];
      if (member[a])
        h += ins(C, a);
    }
    return h == d;
  }
  map<int, vector<int>> G;
  for (int i = 1; i < 16; ++i)
    for (int j = 1; j < 16; ++j) {
      int x = X(i, j);
      G[red(b, x)].push_back(x);
    }
  B H{};
  int h = 0;
  for (int z : G[0])
    h += ins(H, z);
  if (h == d)
    return true;
  if (d == r)
    return false;
  for (auto &[x, L] : G)
    if (x) {
      B C = H;
      int n = h;
      for (int z : L)
        n += ins(C, z);
      if (n > d)
        return true;
      if (r - d == 2)
        for (auto &[y, R] : G)
          if (y > x) {
            B D = C;
            int m = n;
            for (int z : R)
              m += ins(D, z);
            if (G.count(x ^ y))
              for (int z : G.at(x ^ y))
                m += ins(D, z);
            if (m == r)
              return true;
          }
    }
  return false;
}
void two(array<int, 4> T) {
  for (int k : {3, 4}) {
    array<int, 5> tested{}, accepted{};
    auto visit = [&](auto &&self, int a, int left, int bad,
                     array<int, 4> V) -> void {
      if (left == 0) {
        if (bad) {
          tested[bad]++;
          accepted[bad] += enough(V, 8 - k);
        }
        return;
      }
      for (int i = a; i + left <= 64; i++) {
        auto W = V;
        int x = i / 16, b = 1 << (i % 16);
        W[x] ^= b;
        self(self, i + 1, left - 1, bad + !(T[x] & b), W);
      }
    };
    visit(visit, 0, k, 0, T);
    for (int j = 1; j <= k; j++)
      cout << tested[j] << " " << accepted[j] << " ";
    cout << endl;
  }
}

set<B> saved;
int countlist[20], pass[4];
int main() {
  array<int, 4> T{};
  B b{};
  for (int i = 0; i < 4; i++) {
    T[i] = 33 << (8 * (i / 2) + 2 * (i % 2));
  }
  two(T);
  // Add E_11 at (output 0,input 0) in the first block.
  T[3] ^= 1;
  for (int f : T)
    ins(b, f);
  map<int, vector<int>> groups;
  for (int i = 1; i < 16; i++)
    for (int j = 1; j < 16; j++)
      groups[red(b, X(i, j))].push_back(i * 16 + j);
  vector<int> P;
  for (auto [x, v] : groups)
    if (x)
      P.push_back(x);
  auto test = [&](vector<int> &L) {
    vector<int> M;
    for (int z : L)
      M.push_back(X(z >> 4, z & 15));
    B C{};
    for (int m : M)
      if (!ins(C, m))
        return;
    vector<int> S(7);
    for (int j = 0; j < 4; j++) {
      bool seen = false;
      for (int v = 1; v < 128; v++) {
        int u = 0;
        for (int i = 0; i < 7; i++)
          if (v >> i & 1)
            u ^= M[i];
        if (u != T[j])
          continue;
        for (int i = 0; i < 7; i++)
          if (v >> i & 1)
            S[i] ^= 1 << j;
        seen = true;
      }
      assert(seen);
    }
    for (int z : S)
      if (!z) {
        countlist[0]++;
        return;
      }
    countlist[1]++;
    for (int i = 0; i < 7; i++)
      cout << S[i] << " " << L[i] << " ";
    cout << endl;
    // The missing center row and column can contain multiples of the leaf
    // labels.
    int A[2][128];
    A[0][0] = A[1][0] = 0;
    for (int v = 1; v < 128; v++) {
      int k = __builtin_ctz(v);
      A[0][v] = A[0][v & (v - 1)] ^ X(S[k], L[k] >> 4);
      A[1][v] = A[1][v & (v - 1)] ^ X(S[k], L[k] & 15);
    }
    for (int c = 0; c < 4; c++) {
      int u = 15 << (4 * (c ^ 2)), t = 15 << (4 * (c ^ 1));
      for (int x = 1; x < 128; x++)
        if (!(A[0][x] & ~u))
          for (int y = 1; y < 128; y++)
            if (!(A[1][y] & ~t)) {
              int p = 0;
              for (int k = 0; k < 7; k++)
                if ((x & y) >> k & 1)
                  p ^= S[k];
              if ((p & ((1 << c) | (1 << (c ^ 3)))) == (1 << c)) {
                if (pass[c]++ == 0) {
                  for (int k = 0; k < 7; k++)
                    cout << S[k] << "," << L[k] << " ";
                  cout << c << " " << x << " " << y << endl;
                }
              }
            }
    }
  };
  for (int x : P)
    for (int y : P)
      if (y > x)
        for (int z : P)
          if (z > y && z != (x ^ y)) {
            // Generate every quotient three-space with a rank-one generating
            // list.
            vector<int> L;
            for (int h : {0, x, y, z, x ^ y, x ^ z, y ^ z, x ^ y ^ z})
              if (groups.count(h))
                L.insert(L.end(), groups[h].begin(), groups[h].end());
            if (L.size() < 7)
              continue;
            B D = b;
            for (int h : L)
              ins(D, X(h >> 4, h & 15));
            for (int i = 15; i >= 0; i--)
              if (D[i]) {
                int k = D[i];
                D[i] = 0;
                D[i] = red(D, k);
              }
            if (!saved.insert(D).second)
              continue;
            assert(L.size() < 20);
            countlist[L.size()]++;
            vector<int> v;
            function<void(int)> rec = [&](int i) {
              if (v.size() == 7) {
                test(v);
                return;
              }
              for (int h = i; h + 7 - v.size() <= L.size(); h++) {
                v.push_back(L[h]);
                rec(h + 1);
                v.pop_back();
              }
            };
            rec(0);
          }
  for (int z : countlist)
    cout << z << " ";
  cout << endl;
  for (int z : pass)
    cout << z << " ";
  cout << endl;
}
