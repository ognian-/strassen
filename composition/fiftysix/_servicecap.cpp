// Integral relations of six extra readings with the LV frame.
#include <algorithm>
#include <cassert>
#include <iostream>
using namespace std;

constexpr int n = 435, k = 6;
bool catalog = false;
int a[k][n], rest[k + 1][n], best[n], witness[n][k], b[k], lim, left_jobs;
void visit(const int *s, int i, bool started) {
  if (!left_jobs)
    return;
  if (i == k) {
    if (catalog) {
      if (started && s[267] == 0) {
        for (int v : b)
          cout << v << " ";
        cout << "\n";
      }
      return;
    }
    for (int j = 0; j < n; ++j)
      if (!best[j] && abs(s[j]) == 1) {
        best[j] = lim;
        for (int t = 0; t < k; ++t)
          witness[j][t] = s[j] * b[t];
        --left_jobs;
      }
    return;
  }
  int v[n];
  for (b[i] = started ? -lim : 0; b[i] <= lim; ++b[i]) {
    bool ok = true;
    for (int j = 0; j < n; ++j) {
      v[j] = s[j] + b[i] * a[i][j];
      if (abs(v[j]) > lim * (1 + rest[i + 1][j])) {
        ok = false;
        break;
      }
    }
    if (ok)
      visit(v, i + 1, started || b[i]);
  }
}
int main() {
  int jobs;
  cin >> jobs;
  while (jobs-- > 0) {
    for (auto &row : a)
      for (auto &x : row) {
        cin >> x;
        assert(cin && abs(x) <= 21);
      }
    for (int j = 0; j < n; ++j)
      for (int i = k - 1; i >= 0; --i)
        rest[i][j] = rest[i + 1][j] + abs(a[i][j]);
    int start[n] = {};
    fill(best, best + n, 0);
    left_jobs = n;
    for (lim = 1; left_jobs; ++lim) {
      assert(lim <= 21);
      visit(start, 0, false);
    }
    for (int j = 0; j < n; ++j) {
      cout << best[j];
      for (int v : witness[j])
        cout << " " << v;
      cout << "\n";
    }
  }
  // The final input is the 12-move case.
  int start[n] = {};
  left_jobs = n;
  lim = 12;
  catalog = true;
  visit(start, 0, false);
}
