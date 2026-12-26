// Largest common-coordinate discount compatible with all static shortest
// prices. All sign and ratio comparisons use integer products.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
using namespace std;
namespace {
constexpr int N = 28, L = 16;
using Row = array<int, N>;
using Mat = array<Row, N>;
int h, k, n[L];
Mat g[L], score[L];
Row charge[L], remaining[L + 1];
int best = 0, den = 1;
int start, move_id, target;
long long visited = 0;
array<int, L> assignment;

bool visit(int i, Row value) {
  ++visited;
  for (int r = 0; r < k; r++)
    if (value[r] + remaining[i][r] <= 0)
      return false;
  if (i == h)
    return true;
  // Put the required comparison against the same split first.
  for (int p = 0; p < n[i]; p++) {
    if (value[target] + score[i][p][target] + remaining[i + 1][target] <= 0)
      continue;
    Row a = value;
    for (int r = 0; r < k; r++)
      a[r] += score[i][p][r];
    assignment[i] = p;
    if (visit(i + 1, a))
      return true;
  }
  return false;
}

bool check() {
  for (int i = h - 1; i >= 0; i--) {
    for (int j = 0; j < k; j++) {
      int b = -1000000;
      for (int p = 0; p < n[i]; p++) {
        int t = den * g[i][p][j] - best * charge[i][p];
        score[i][p][j] = t;
        b = max(b, t);
      }
      remaining[i][j] = remaining[i + 1][j] + b;
    }
  }
  Row zero{};
  return visit(0, zero);
}

void raise() {
  int cost = 0;
  Row sum{};
  for (int i = 0; i < h; i++) {
    auto p = assignment[i];
    cost += charge[i][p];
    for (int j = 0; j < k; j++)
      sum[j] += g[i][p][j];
  }
  int gain = *min_element(sum.begin(), sum.begin() + k);
  assert(cost > 0 && gain * den > cost * best);
  int q = gcd(gain, cost);
  best = gain / q;
  den = cost / q;
  cout << start << ' ' << move_id << ' ' << target << ' ' << gain << ' '
       << cost;
  for (int i = 0; i < h; i++)
    cout << ' ' << assignment[i];
  cout << '\n';
}
} // namespace
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  cin >> h >> k;
  assert(h <= L && k <= N);
  for (int i = 0; i < h; i++) {
    cin >> n[i];
    assert(n[i] <= N);
  }
  int trials = 0;
  Mat from[L], to[L];
  while (cin >> start >> move_id) {
    for (int i = 0; i < h; i++)
      for (int p = 0; p < n[i]; p++) {
        cin >> charge[i][p];
        for (int j = 0; j < k; j++)
          cin >> from[i][p][j];
        for (int j = 0; j < k; j++)
          cin >> to[i][p][j];
      }
    assert(cin);
    for (target = 0; target < k; target++) {
      ++trials;
      for (int i = 0; i < h; i++)
        for (int p = 0; p < n[i]; p++)
          for (int j = 0; j < k; j++)
            g[i][p][j] = from[i][p][j] - to[i][p][target];
      while (check())
        raise();
    }
  }
  cout << -1 << ' ' << trials << ' ' << visited << ' ' << best << ' ' << den
       << '\n';
}
