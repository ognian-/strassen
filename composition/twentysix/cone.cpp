// Normalized maximal minors of the measured stack. Build exact homogeneous
// coefficients, then verify every leaf of the supplied dyadic triangulation.
#include <algorithm>
#include <array>
#include <cassert>
#include <gmpxx.h>
#include <iostream>
#include <vector>
using namespace std;
using Z = mpz_class;
using Row = array<Z, 14>;
using Basis = array<array<Z, 6>, 3>;
using Point = array<Z, 6>;
using Triple = array<int, 3>;
using Wedge = array<Z, 364>;
array<array<int, 21>, 14> measurement;
array<Triple, 21> grid;
array<array<long, 21>, 21> adjoint;
Point point(Basis &f, Triple r) {
  Point a = {};
  for (int h = 0; h < 3; h++)
    for (int j = 0; j < 6; j++)
      a[j] += f[h][j] * r[h];
  return a;
}
Row image(const Point &u, int i) {
  Row row = {};
  int h = 0;
  for (int k = 0; k < 6; k++)
    for (int l = k; l < 6; l++, h++) {
      if (i != k && i != l)
        continue;
      for (int a = 0; a < 14; a++)
        if (measurement[a][h])
          row[a] += measurement[a][h] * u[i == k ? l : k];
    }
  return row;
}
void coordinates(Point u, Point w, Wedge &values) {
  int j = 0;
  while (!u[j])
    j++;
  Row r[11];
  for (int k = 0; k < 6; k++)
    r[k] = image(u, k);
  for (int k = 0; k < 6; k++)
    if (k != j)
      r[6 + k - (k > j)] = image(w, k);
  int sign = (j + 13) % 2 ? -1 : 1;
  Z d = 1;
  vector<int> piv, other;
  for (int h = 0; h < 14; h++) {
    int i = piv.size(), a = i;
    while (a < 11 && !r[a][h])
      a++;
    if (a == 11) {
      other.push_back(h);
      if (h % 2)
        sign = -sign;
      continue;
    }
    piv.push_back(h);
    if (i != a) {
      sign = -sign;
      swap(r[i], r[a]);
    }
    Z z = r[i][h];
    for (int k = 0; k < 11; k++)
      if (i != k) {
        Z m = r[k][h];
        for (int l = 0; l < 14; l++) {
          Z q = z * r[k][l] - m * r[i][l];
          mpz_divexact(r[k][l].get_mpz_t(), q.get_mpz_t(), d.get_mpz_t());
        }
      }
    d = z;
  }
  assert(piv.size() == 11 && other.size() == 3);
  Z P[14][3];
  for (int i = 0; i < 3; i++) {
    P[other[i]][i] = d;
    for (int k = 0; k < 11; k++)
      P[piv[k]][i] = -r[k][other[i]];
  }
  Z den = sign * d * d * u[j];
  int index = 0;
  for (int a = 0; a < 14; a++)
    for (int b = a + 1; b < 14; b++) {
      Z A = P[a][1] * P[b][2] - P[a][2] * P[b][1];
      Z B = P[a][2] * P[b][0] - P[a][0] * P[b][2];
      Z C = P[a][0] * P[b][1] - P[a][1] * P[b][0];
      for (int c = b + 1; c < 14; c++) {
        Z q = A * P[c][0] + B * P[c][1] + C * P[c][2];
        Z &v = values[index++];
        mpz_divexact(v.get_mpz_t(), q.get_mpz_t(), den.get_mpz_t());
        assert(v * den == q);
      }
    }
  assert(index == 364);
}
using Grid = vector<Wedge>;
Grid coefficients(Basis &f, Basis &g) {
  Grid a(441), b(441);
  for (int i = 0; i < 21; i++)
    for (int j = 0; j < 21; j++)
      coordinates(point(f, grid[i]), point(g, grid[j]), a[21 * i + j]);
  for (int axis = 0; axis < 2; axis++) {
    for (int i = 0; i < 21; i++)
      for (int j = 0; j < 21; j++) {
        auto &row = b[21 * i + j];
        for (auto &x : row)
          x = 0;
        for (int k = 0; k < 21; k++)
          if (long c = adjoint[i][k]) {
            auto &u = a[21 * j + k];
            for (int l = 0; l < 364; l++)
              row[l] += c * u[l];
          }
      }
    swap(a, b);
  }
  return a;
}
int binom(int n, int k) {
  int v = 1;
  for (int i = 1; i <= k; i++)
    v = v * (n - i + 1) / i;
  return v;
}
// Replace ray a by (a+b)/2 in one triangle. Multiply each transformed
// coefficient by 32, keeping the change of variables integral.
void change(vector<Z> &v, int axis, int a, int b) {
  vector<Z> w(441);
  int x = axis ? 1 : 21, y = 22 - x;
  for (int i = 0; i < 21; i++)
    for (int j = 0; j < 21; j++) {
      auto h = grid[i];
      for (int k = 0; k <= h[a]; k++) {
        auto p = h;
        p[a] -= k;
        p[b] += k;
        int t = find(grid.begin(), grid.end(), p) - grid.begin();
        assert(t < 21);
        w[i * x + j * y] += binom(h[b] + k, k) * v[t * x + j * y];
      }
      w[i * x + j * y] <<= 5 - h[a];
    }
  swap(v, w);
}
int leaves, depth;
Z least;
int region;
void check(Grid &A, vector<Triple> &path) {
  int n;
  cin >> n;
  if (n == -1) {
    int h, i, j;
    cin >> h >> i >> j;
    assert(cin && 0 <= h && h <= 1 && 0 <= i && i < 3 && 0 <= j && j < 3 &&
           i != j);
    for (int u = 0; u < 2; u++) {
      path.push_back({h, i, j});
      check(A, path);
      path.pop_back();
      swap(i, j);
    }
    return;
  }
  assert(0 < n && n <= 364);
  vector<Z> p(441);
  for (int k = 0; k < n; k++) {
    int c;
    long w;
    cin >> c >> w;
    assert(cin && 0 <= c && c < 364);
    for (int j = 0; j < 441; j++)
      p[j] += w * A[j][c];
  }
  for (auto [h, a, b] : path)
    change(p, h, a, b);
  Z lo = *min_element(p.begin(), p.end());
  assert(lo > 0);
  if (!leaves || lo < least)
    least = lo;
  leaves++;
  depth = max(depth, int(path.size()));
}
int main() {
  for (auto &r : measurement)
    for (auto &z : r)
      cin >> z;
  for (auto &r : grid)
    for (auto &x : r)
      cin >> x;
  for (auto &r : adjoint)
    for (auto &x : r)
      cin >> x;
  int n;
  cin >> n;
  for (region = 0; region < n; region++) {
    Basis f, g;
    for (auto &r : f)
      for (auto &x : r)
        cin >> x;
    for (auto &r : g)
      for (auto &x : r)
        cin >> x;
    Grid A = coefficients(f, g);
    leaves = depth = 0;
    vector<Triple> path;
    check(A, path);
    cout << region << " " << leaves << " " << depth << " " << least << endl;
  }
  assert(cin);
  long more;
  assert(!(cin >> more));
}
