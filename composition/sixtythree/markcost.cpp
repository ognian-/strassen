// Seven ordered physical rows. Reject any pair of deletions with a non-diagonal
// collision.
#include <algorithm>
#include <array>
#include <cassert>
#include <functional>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using P = array<long long, 2>;
P operator-(P a, P b) { return {a[0] - b[0], a[1] - b[1]}; }
long long det(P a, P b) { return a[0] * b[1] - b[0] * a[1]; }
int cost[2048], s[7], mincost = 999, ng;
P a[2048], v[7];
long long considered;
using Five = array<int, 5>;
vector<Five> sub;
vector<pair<Five, Five>> aligns;
bool pass() {
  for (auto [I, J] : aligns) {
    // Eliminate the two nuisance coefficients on row differences first.
    P D[5], U[5];
    int w = -1, x = -1;
    for (int i = 0; i < 5; i++) {
      D[i] = v[J[i]] - v[I[i]];
      U[i] = v[I[i]] - v[I[0]];
      if (D[i] != P{0, 0}) {
        if (w < 0)
          w = i;
        else if (det(D[w], D[i]))
          x = i;
      }
    }
    long long last[5], A[5][2];
    int z = 0;
    if (w < 0)
      continue;
    for (int i = 0; i < 5; i++)
      if (i != w && i != x) {
        long long p, q = 0, r;
        if (x < 0) {
          int b = D[w][0] == 0;
          p = D[w][b];
          r = D[i][b];
        } else {
          p = det(D[w], D[x]);
          r = det(D[i], D[x]);
          q = det(D[w], D[i]);
        }
        A[z][0] = p - r - q;
        A[z][1] = p * U[i][0] - r * U[w][0] - (x < 0 ? 0 : q * U[x][0]);
        // Save last coefficient separately
        last[z++] = p * U[i][1] - r * U[w][1] - (x < 0 ? 0 : q * U[x][1]);
      }
    // Three columns must remain independent after projecting out those
    // differences.
    auto nonzero = [&](int i, int j, int k) {
      return (__int128)last[i] * (A[j][0] * A[k][1] - A[k][0] * A[j][1]) +
             (__int128)last[j] * (A[k][0] * A[i][1] - A[i][0] * A[k][1]) +
             (__int128)last[k] * (A[i][0] * A[j][1] - A[j][0] * A[i][1]);
    };
    if (!nonzero(0, 1, 2) &&
        (z == 3 ||
         (!nonzero(0, 1, 3) && !nonzero(0, 2, 3) && !nonzero(1, 2, 3))))
      return false;
  }
  return true;
}
void rec(int i, int sum) {
  if (i == 7) {
    if (lexicographical_compare(s, s + 7, rbegin(s), rend(s)))
      return;
    considered++;
    if (!pass())
      return;
    mincost = sum;
    cerr << "counterexample at " << sum << endl;
    exit(1);
    return;
  }
  for (int j = 0; j < ng; j++) {
    if (sum + cost[j] + (6 - i) * cost[0] >= mincost)
      break;
    bool ok = true;
    // No five points collinear, counting repetitions.
    int equal = 0;
    for (int k = 0; k < i; k++) {
      if (j == s[k]) {
        if (++equal >= 3)
          ok = false;
        continue;
      }
      int on = 1;
      for (int l = 0; l < i; l++)
        if (!det(v[l] - a[j], v[k] - a[j]))
          on++;
      if (on >= 5) {
        ok = false;
        break;
      }
    }
    if (!ok)
      continue;
    v[i] = a[j];
    s[i] = j;
    rec(i + 1, sum + cost[j]);
  }
}
int main() {
  for (int i = 0; i < 7; i++)
    for (int j = i + 1; j < 7; j++) {
      Five f;
      int k = 0;
      for (int l = 0; l < 7; l++)
        if (l != i && l != j)
          f[k++] = l;
      sub.push_back(f);
    }
  for (int diff : {2, 3, 1, 5, 4})
    for (auto i : sub)
      for (auto j : sub)
        if (i < j && inner_product(i.begin(), i.end(), j.begin(), 0, plus<>(),
                                   not_equal_to<>()) == diff)
          aligns.push_back({i, j});
  cin >> mincost;
  int id = 0;
  assert(aligns.size() == 210);
  while (cin >> ng) {
    assert(ng < 2048);
    for (int j = 0; j < ng; j++)
      cin >> cost[j] >> a[j][0] >> a[j][1];
    assert(ng > 0);
    id++;
    rec(0, 0);
  }
  cout << id << " " << considered << endl;
}
