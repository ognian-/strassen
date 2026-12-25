// Exact integer row elimination on the lifted third-group equations.
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using Row = array<int64_t, 7>;
using Mat = array<Row, 7>;
void reduce(Mat &A) {
  int k = 0;
  for (int i = 0; i < 7; i++) {
    int j = k;
    while (j < 7 && !A[j][i])
      ++j;
    if (j == 7)
      continue;
    swap(A[k], A[j]);
    auto m = A[k][i];
    for (int u = 0; u < 7; u++)
      if (u != k && A[u][i]) {
        auto n = A[u][i];
        int64_t g = 0;
        for (int j = 0; j < 7; j++) {
          assert(abs(A[u][j]) < 100000000 && abs(A[k][j]) < 100000000);
          A[u][j] = m * A[u][j] - n * A[k][j];
          g = gcd(g, A[u][j]);
        }
        if (g)
          for (auto &x : A[u])
            x /= g;
      }
    ++k;
  }
  for (auto &r : A)
    for (auto w : r)
      if (w) {
        if (w < 0)
          for (auto &x : r)
            x = -x;
        break;
      }
}
bool possible(const Mat &A) {
  for (auto &r : A) {
    int n = 0;
    for (auto a : r)
      if (a)
        n++;
    if (n == 1)
      return false;
  }
  return true;
}
int main() {
  int l, n, m, q;
  while (cin >> l >> n >> m >> q) {
    vector<array<int, 7>> M(n);
    for (auto &w : M)
      for (auto &z : w)
        cin >> z;
    map<Mat, int> ok;
    for (int x = 0; x < q; x++) {
      vector<Row> D(m);
      for (auto &r : D)
        for (auto &t : r)
          cin >> t;
      for (int id = 0; id < n; id++) {
        auto &w = M[id];
        Mat A;
        for (int j = 0; j < 7; j++)
          A[j] = D[w[j]];
        reduce(A);
        if (!possible(A))
          continue;
        ok[A]++;
      }
    }
    cout << ok.size() << '\n';
    for (auto &[A, v] : ok) {
      for (auto &r : A)
        for (auto x : r)
          cout << x << " ";
      cout << v;
      cout << '\n';
    }
  }
}
