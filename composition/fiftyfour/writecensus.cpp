// Evaluate sums of local price functions on the full product of basis choices.
// Two coordinates vary inside each tile. All reported bills count scalar
// writes.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <vector>
using namespace std;
namespace {
constexpr int N = 28, M = 12, tile = N * 32, size_limit = 512;
using Value = int16_t;
using Cost = array<Value, N>;
struct Function {
  vector<Cost> axes;
  int start;
};
struct Cell {
  array<long long, size_limit> freq{};
  int best = -1;
  long long first = numeric_limits<long long>::max();
  void add(int v, long long id) {
    assert(v >= 0 && v < size_limit);
    freq[v]++;
    if (v > best || (v == best && id < first)) {
      best = v;
      first = id;
    }
  }
  void merge(const Cell &b) {
    for (int i = 0; i < size_limit; i++)
      freq[i] += b.freq[i];
    if (b.best > best || (b.best == best && b.first < first)) {
      best = b.best;
      first = b.first;
    }
  }
};
struct Input {
  vector<int> dim;
  vector<vector<Function>> scores;
  vector<pair<int, int>> differences;
  bool read() {
    int n, m, r;
    if (!(cin >> n >> m >> r))
      return false;
    assert(n >= 2 && m <= M);
    dim.resize(n);
    for (int &k : dim) {
      cin >> k;
      assert(k <= N && k > 0);
    }
    differences.resize(r);
    for (auto &[a, b] : differences)
      cin >> a >> b;
    scores.resize(m);
    for (auto &P : scores) {
      int t;
      cin >> t;
      P.resize(t);
      assert(t > 0);
      for (auto &p : P) {
        cin >> p.start;
        p.axes.resize(n);
        int mx = p.start;
        for (int i = 0; i < n; i++) {
          for (int j = 0; j < dim[i]; j++)
            cin >> p.axes[i][j];
          mx += *max_element(p.axes[i].begin(), p.axes[i].end());
        }
        assert(mx < 30000);
      }
    }
    assert(cin);
    return true;
  }
  vector<Cell> solve() {
    int n = dim.size(), m = scores.size(), u = dim[n - 2], v = dim[n - 1];
    int tiles = 1;
    for (int i = 0; i < n - 2; i++)
      tiles *= dim[i];
    vector<Cell> result(m + differences.size());
#pragma omp parallel num_threads(4)
    {
      vector<Cell> local(result.size());
      alignas(64) Value fees[M][tile];
      vector<int> pos(n - 2);
#pragma omp for schedule(static)
      for (int q = 0; q < tiles; q++) {
        int p = q;
        for (int j = n - 3; j >= 0; j--) {
          pos[j] = p % dim[j];
          p /= dim[j];
        }
        for (int j = 0; j < m; j++) {
          auto dest = fees[j];
          fill(dest, dest + u * 32, Value(30000));
          for (auto &f : scores[j]) {
            int k = f.start;
            for (int i = 0; i < n - 2; i++)
              k += f.axes[i][pos[i]];
            const auto &last = f.axes.back();
            for (int i = 0; i < u; i++) {
              Value t = k + f.axes[n - 2][i];
              auto row = dest + 32 * i;
              for (int r = 0; r < N; r++)
                row[r] = min(row[r], Value(t + last[r]));
            }
          }
        }
        for (int k = 0; k < m; k++) {
          for (int i = 0; i < u; i++)
            for (int j = 0; j < v; j++)
              local[k].add(fees[k][i * 32 + j], (1LL * q * u + i) * v + j);
        }
        int k = m;
        for (auto [a, b] : differences) {
          for (int i = 0; i < u; i++)
            for (int j = 0; j < v; j++) {
              int r = i * 32 + j;
              local[k].add(fees[a][r] - fees[b][r], (1LL * q * u + i) * v + j);
            }
          ++k;
        }
      }
#pragma omp critical
      for (size_t i = 0; i < local.size(); i++)
        result[i].merge(local[i]);
    }
    return result;
  }
};
} // namespace
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  Input a;
  while (a.read()) {
    for (auto &row : a.solve()) {
      cout << row.best << ' ' << row.first;
      for (int i = 0; i <= row.best; i++)
        cout << ' ' << row.freq[i];
      cout << '\n';
    }
    cout.flush();
  }
}
