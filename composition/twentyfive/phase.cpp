// Nonnegative Bellman differences telescope to the regret of an order.
// Solve on downward-rounded clock readings, then keep the entire proved
// uncertainty band for exact repricing on the original intervals.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using I = long long;
constexpr int N = 14, P = 1 << N, K = 140;
using Scores = array<I, K>;
Scores suffix[P], extra[P][N];
using Input = array<int, 16>;
Input edges[2][P][N];
array<I, 16> prices[K];
I dead[2][P];
int step[K], path[N];
long long visited, leaves;
int main() {
  ios::sync_with_stdio(false);
  for (int t = 0; t < 2; t++) {
    for (int j = 0; j < N; j++)
      cin >> dead[t][1 << j];
    for (int s = 1; s < P; s++)
      dead[t][s] = dead[t][s & (s - 1)] | dead[t][s & -s];
    for (int s = 0; s < P; s++)
      for (int j = 0; j < N; j++)
        if (!(s >> j & 1))
          for (auto &a : edges[t][s][j])
            cin >> a;
  }
  int n;
  I band;
  cin >> n >> band;
  assert(n == K && band < 100000000);
  for (int i = 0; i < n; i++) {
    cin >> step[i];
    for (I &a : prices[i])
      cin >> a;
  }
  for (int s = P - 2; s >= 0; s--) {
    suffix[s].fill(I(1) << 60);
    for (int j = 0; j < N; j++)
      if (!(s >> j & 1)) {
        int p = s | (1 << j);
        for (int i = 0; i < n; i++) {
          I val = suffix[p][i];
          for (int k = 0; k < 16; k++)
            val += edges[step[i]][s][j][k] * prices[i][k];
          assert(0 <= val && val < (I(1) << 60));
          extra[s][j][i] = val;
          suffix[s][i] = min(suffix[s][i], val);
        }
      }
    for (int j = 0; j < N; j++)
      if (!(s >> j & 1))
        for (int i = 0; i < n; i++)
          extra[s][j][i] -= suffix[s][i];
  }
  int a, b;
  while (cin >> a >> b) {
    I limit = I(1) << 60;
    int t = step[a], v = step[b - 1];
    auto solve = [&](auto &self, int s, int h, const Scores &paid,
                     bool emit) -> void {
      visited++;
      if (dead[t][s] == dead[t][P - 1] && dead[v][s] == dead[v][P - 1]) {
        I value = *max_element(paid.begin() + a, paid.begin() + b);
        if (emit) {
          leaves++;
          cout << h;
          for (int k = 0; k < h; k++)
            cout << " " << path[k];
          cout << " " << value << "\n";
        } else
          limit = min(limit, value - 1);
        return;
      }
      array<pair<I, int>, N> next;
      int q = 0;
      for (int j = 0; j < N; j++)
        if (!(s >> j & 1)) {
          I val = 0;
          for (int i = a; i < b && val <= limit; i++)
            val = max(val, paid[i] + extra[s][j][i]);
          if (val <= limit)
            next[q++] = {val, j};
        }
      sort(next.begin(), next.begin() + q);
      for (int r = 0; r < q && next[r].first <= limit; r++) {
        int j = next[r].second;
        Scores score;
        for (int i = a; i < b; i++)
          score[i] = paid[i] + extra[s][j][i];
        path[h] = j;
        self(self, s | (1 << j), h + 1, score, emit);
      }
    };
    visited = leaves = 0;
    solve(solve, 0, 0, Scores{}, false);
    cout << "-1 " << a << " " << b << " " << limit + 1 << " " << visited
         << endl;
    limit += 1 + band * 2;
    visited = 0;
    solve(solve, 0, 0, Scores{}, true);
    cout << "-2 " << visited << " " << leaves << endl;
  }
}
