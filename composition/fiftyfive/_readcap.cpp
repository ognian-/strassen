// Coefficient prices on a fixed set of backups. Every scenario has its own
// decoder.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;
namespace {
constexpr int n = 429;
int k, a[8][n], rest[8][n], lim;
int jobs;
bool seen[n];
long long tested;
bool full, single;
void visit(const int *s, int i, int count) {
  if (!jobs)
    return;
  assert(i <= k && k <= 7);
  if (i == k || i > 6) {
    tested++;
    for (int j = 0; j < n; j++)
      if (!seen[j] && abs(s[j]) == 1) {
        seen[j] = true;
        jobs--;
      }
    return;
  }
  int v[n];
  // A linear combination and its negative cover the same erasures.
  int left = count == 0 ? 0 : -lim;
  for (int u = left; u <= lim; u++) {
    if (single && u && count)
      continue;
    for (int j = 0; j < n; j++)
      v[j] = s[j] + u * a[i][j];
    bool possible = true;
    if (full)
      for (int j = 0; j < n; j++)
        if (abs(v[j]) > lim * (1 + rest[i + 1][j])) {
          possible = false;
          break;
        }
    if (possible)
      visit(v, i + 1, count + (u != 0));
  }
}
} // namespace
int main() {
  while (cin >> k) {
    assert(k >= 1 && k <= 7);
    for (int i = 0; i < k; i++)
      for (auto &x : a[i])
        cin >> x;
    assert(cin);
    for (int j = 0; j < n; j++) {
      rest[k][j] = 0;
      for (int i = k - 1; i >= 0; i--)
        rest[i][j] = rest[i + 1][j] + abs(a[i][j]);
    }
    int start[n] = {};
    for (int mode = 0; mode <= 2; mode++) {
      full = (mode != 0);
      single = (mode == 2);
      jobs = n;
      fill(seen, seen + n, false);
      if (single)
        for (int j = 0; j < n; j++) {
          bool m = false;
          for (int i = 0; i < k; i++)
            m |= abs(a[i][j]) == 1;
          if (!m) {
            seen[j] = true;
            jobs--;
          }
        }
      int last = -1;
      for (lim = 1; jobs; lim++) {
        assert(lim <= 100);
        tested = 0;
        last = find(seen, seen + n, false) - seen;
        visit(start, 0, 0);
        cout << jobs << " ";
      }
      cout << "-1 " << last << "\n";
    }
  }
}
