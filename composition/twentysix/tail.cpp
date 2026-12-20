// Count all orders meeting the joint two-window tail lower bound.
// State costs are downward-rounded at the two nonzero triangle vertices.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;
using I = long long;
constexpr int N = 14, P = 1 << N, K = 42;
using Scores = array<I, K>;
Scores suffix[P], extra[P][N];
array<I, 16> prices[K];
I dead[2][P], visits, hist[N + 1], upper[N + 1], high[3], target, error;
int step[K], path[N];
void visit(int s, int d, const Scores &cost) {
  visits++;
  if (dead[0][s] == dead[0][P - 1] && dead[1][s] == dead[1][P - 1]) {
    I a = max(cost[0], cost[1]);
    I b = *max_element(cost.begin() + 2, cost.begin() + 22);
    I c = *max_element(cost.begin() + 22, cost.end());
    high[0] = max(high[0], a);
    high[1] = max(high[1], b);
    high[2] = max(high[2], c);
    assert(a <= target && b <= target + error);
    hist[d]++;
    if (max(b, c) <= target - error) {
      if (!upper[d]) {
        cout << d;
        for (int i = 0; i < d; i++)
          cout << " " << path[i];
        cout << '\n';
      }
      upper[d]++;
    }
    return;
  }
  for (int j = 0; j < N; j++)
    if (!(s >> j & 1)) {
      auto &e = extra[s][j];
      if (cost[0] + e[0] > target || cost[1] + e[1] > target)
        continue;
      int k = 2;
      while (k < 22 && cost[k] + e[k] <= target + error)
        k++;
      if (k < 22)
        continue;
      Scores u;
      for (k = 0; k < K; k++)
        u[k] = cost[k] + e[k];
      path[d] = j;
      visit(s | 1 << j, d + 1, u);
    }
}
int main() {
  ios::sync_with_stdio(false);
  cin >> target >> error;
  for (int k = 0; k < K; k++) {
    cin >> step[k];
    for (auto &x : prices[k])
      cin >> x;
  }
  for (int w = 0; w < 2; w++) {
    for (int j = 0; j < N; j++)
      cin >> dead[w][1 << j];
    for (int s = 1; s < P; s++)
      dead[w][s] = dead[w][s & (s - 1)] | dead[w][s & -s];
    for (int s = 0; s < P; s++)
      for (int j = 0; j < N; j++)
        if (!(s >> j & 1)) {
          int row[16];
          for (int &x : row)
            cin >> x;
          for (int k = 0; k < K; k++)
            if (step[k] == w)
              for (int h = 0; h < 16; h++)
                extra[s][j][k] += prices[k][h] * row[h];
        }
  }
  assert(cin);
  for (int s = P - 2; s >= 0; s--) {
    suffix[s].fill(I(1) << 60);
    for (int j = 0; j < N; j++)
      if (!(s >> j & 1)) {
        auto &v = extra[s][j];
        for (int k = 0; k < K; k++) {
          v[k] += suffix[s | 1 << j][k];
          assert(0 <= v[k] && v[k] < (I(1) << 60));
          suffix[s][k] = min(v[k], suffix[s][k]);
        }
      }
    for (int j = 0; j < N; j++)
      if (!(s >> j & 1))
        for (int k = 0; k < K; k++)
          extra[s][j][k] -= suffix[s][k];
  }
  visit(0, 0, Scores{});
  cout << visits << " " << high[0] << " " << high[1] << " " << high[2] << "\n";
  for (auto &a : {hist, upper}) {
    for (int j = 0; j <= N; j++)
      cout << a[j] << " ";
    cout << "\n";
  }
}
