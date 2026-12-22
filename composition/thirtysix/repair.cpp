// Degree-five evaluation on a ternary kernel. Punctures with a modular
// defect are returned for exact characteristic-zero analysis in Python.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
constexpr int p = 1000003;
using Z = long long;
using Row = array<int, 21>;
int mod(Z a) { return (a % p + p) % p; }
int mul(int a, int b) { return Z(a) * b % p; }
int inv(int a) {
  int b = 1;
  for (int k = p - 2; k; k >>= 1, a = mul(a, a))
    if (k & 1)
      b = mul(a, b);
  return b;
}
struct Echelon {
  Row table[21] = {};
  int n = 0;
  void add(Row r, int width = 21) {
    for (int i = 0; i < width; i++)
      if (int x = r[i]) {
        auto &v = table[i];
        if (!v[i]) {
          int a = inv(x);
          for (int j = i; j < width; j++)
            v[j] = mul(r[j], a);
          ++n;
          return;
        }
        for (int j = i + 1; j < width; j++)
          r[j] = mod(r[j] - Z(x) * v[j]);
      }
  }
};
int adj(int *t, int a[3][3]) {
  Z x = t[0], y = t[1], z = t[2], d = t[3], e = t[4], f = t[5];
  a[0][0] = mod(d * f - e * e);
  a[0][1] = a[1][0] = mod(z * e - y * f);
  a[0][2] = a[2][0] = mod(y * e - z * d);
  a[1][1] = mod(x * f - z * z);
  a[1][2] = a[2][1] = mod(y * z - x * e);
  a[2][2] = mod(x * d - y * y);
  return mod(x * a[0][0] + y * a[0][1] + z * a[0][2]);
}
using Map = array<Row, 21>;
Map maps[3];
int check(Row v[3], const Map &proj) {
  Row M[3];
  for (int i = 0; i < 3; i++)
    for (int j = 0; j < 21; j++) {
      Z z = 0;
      for (int l = 0; l < 21; l++)
        z += Z(v[i][l]) * proj[j][l];
      M[i][j] = z % p;
    }
  for (int h : {0, 6}) {
    Echelon r;
    for (auto &m : M) {
      Row t{};
      for (int j = 0; j < 6; j++)
        t[j] = m[h + j];
      r.add(t, 6);
    }
    if (r.n != 3)
      return -1;
  }
  Echelon r;
  for (int x = 0; x < 6; x++)
    for (int y = 0; y < 6 - x; y++) {
      int t[21], A[3][3], B[3][3];
      for (int i = 0; i < 21; i++)
        t[i] = (x * M[0][i] + y * M[1][i] + M[2][i]) % p;
      Row s{};
      int j = 0;
      for (int d : {adj(t, A), adj(t + 6, B)})
        for (int h : {1, x, y, x * x, x * y, y * y})
          s[j++] = d * h % p;
      for (auto &a : A) {
        int u[3];
        for (int b = 0; b < 3; b++)
          u[b] = (Z(a[0]) * t[12 + b] + Z(a[1]) * t[15 + b] +
                  Z(a[2]) * t[18 + b]) %
                 p;
        for (auto &b : B)
          s[j++] = (Z(b[0]) * u[0] + Z(b[1]) * u[1] + Z(b[2]) * u[2]) % p;
      }
      r.add(s);
    }
  return r.n;
}
int main() {
  int n;
  cin >> n;
  for (auto &m : maps)
    for (auto &r : m)
      for (int &x : r)
        cin >> x;
  int width;
  cin >> width;
  vector<vector<Row>> banks(n, vector<Row>(width));
  for (auto &m : banks)
    for (auto &r : m)
      for (int &x : r)
        cin >> x;
  assert(cin);
  vector<vector<array<int, 7>>> bad(n);
#pragma omp parallel for schedule(dynamic)
  for (int id = 0; id < n; id++) {
    for (int a = 0; a < width; a++)
      for (int b = a + 1; b < width; b++)
        for (int c = b + 1; c < width; c++)
          for (int d = c + 1; d < width; d++) {
            int tries = 0;
            for (; tries < 2; tries++) {
              Echelon r;
              // Keep 18 independent combinations of the surviving readings.
              Row U[18] = {};
              int pos = 0;
              for (int i = 0; i < width; i++)
                if (i != a && i != b && i != c && i != d) {
                  if (pos < 18)
                    U[pos] = banks[id][i];
                  else {
                    unsigned z = 12167 + tries * 8675 + i;
                    for (auto &row : U) {
                      z = z * 1664525u + 1013904223u;
                      for (int k = 0; k < 21; k++)
                        row[k] = mod(row[k] + Z(z % p) * banks[id][i][k]);
                    }
                  }
                  pos++;
                }
              for (auto &row : U)
                r.add(row);
              if (r.n != 18) {

                continue;
              }
              Row v[3] = {};
              int l = 0;
              for (int i = 0; i < 21; i++)
                if (!r.table[i][i]) {
                  auto &u = v[l++];
                  u[i] = 1;
                  for (int j = i - 1; j >= 0; j--)
                    if (r.table[j][j]) {
                      Z z = 0;
                      for (int k = j + 1; k <= i; k++)
                        z += Z(r.table[j][k]) * u[k];
                      u[j] = mod(-z);
                    }
                }
              int x = check(v, maps[0]), y = check(v, maps[1]),
                  z = check(v, maps[2]);
              if (x == 21 && y == 21 && z == 21)
                break;
            }
            if (tries == 2)
              bad[id].push_back({a, b, c, d, 0, 0, 0});
          }
  }
  for (int i = 0; i < n; i++)
    for (auto &r : bad[i]) {
      cout << i;
      for (int a : r)
        cout << ' ' << a;
      cout << '\n';
    }
}
