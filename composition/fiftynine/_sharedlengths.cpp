// All 12 physical streams with one menu of allowed length pairs.
// Absolute final byte of each block, 8 possible local shears thereafter.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;

using Counts = array<uint16_t, 1152>;
using Pick = array<int, 4>;
constexpr int INF = 1000000000;
struct Stream {
  int n;
  vector<Counts> before;
  map<pair<int, int>, int> memo;
  Stream(int n) : n(n), before(n + 1) {
    for (int i = 0; i < n; ++i) {
      int x, y;
      cin >> x >> y;
      for (int q = 0; q < 8; ++q) {
        int z = x;
        if (q) {
          int d = 1 << (q - 1);
          z = ((x + (y < 0 ? -1 : 1) * ((abs(y) + d / 2) / d) + 512) & 1023) -
              512;
        }
        for (int u = 0; u < 12; u++)
          for (int v = 0; v < 12; v++) {
            int j = q * 144 + u * 12 + v;
            before[i + 1][j] = before[i][j] + (abs(z) >= (1 << u) ||
                                               y < -(1 << v) || y >= (1 << v));
          }
      }
    }
  }
  int value(int i, int h, Pick *pick = nullptr) {
    auto [pos, fresh] = memo.try_emplace({i, h}, INF);
    if (!fresh && !pick)
      return pos->second;
    int term = i + h - 1;
    int score = INF;
    for (int m = 0; m < 144; m++) {
      int u = m / 12 + 1, v = m % 12 + 1;
      if (8 * ((h * (u + v) + 63) >> 6) + 4 >= score)
        continue;
      int raw = before[term + 1][m] - before[term][m];
      int best = INF, t = -1;
      for (int q = 0; q < (i ? 8 : 1); q++) {
        int j = 144 * q + m;
        int k = before[term][j] - before[i][j] + raw;
        if (k < best)
          best = k, t = q;
      }
      if (best > (1 << v))
        continue;
      int cost = 8 * ((h * (u + v) + 22 * best + 63) >> 6) + 4;
      if (cost < score) {
        if (pick)
          *pick = {t, u, v, best};
        score = cost;
      }
    }
    assert(score != INF);
    if (!fresh)
      assert(pos->second == score);
    return pos->second = score;
  }
  void solve(int a, int b, bool show) {
    if (48 * b < n) {
      cout << "-1\n";
      return;
    }
    int best = INF, len = 0;
    uint64_t cut = 0;
    int next[50] = {}, cost[50] = {};
    uint64_t mask[50] = {}, path[50] = {};
    for (int t = 0; t < 48; t++) {
      fill(next, next + 50, INF);
      for (int r = 0; r <= t; r++) {
        int i = (t - r) * a + r * b;
        if (cost[r] == INF || i >= n)
          continue;
        int rem = n - i;
        if (rem <= b) {
          int z = cost[r] + value(i, rem) + 8;
          if (z < best)
            best = z, len = t + 1, cut = path[r];
        }
        for (int w = 0; w < 2; w++) {
          int h = w ? b : a;
          if (h >= rem || t == 47 || rem - h > (47 - t) * b)
            continue;
          int z = cost[r] + value(i, h);
          if (z < next[r + w]) {
            next[r + w] = z;
            mask[r + w] = path[r] | (uint64_t(w) << t);
          }
        }
      }
      swap(next, cost);
      swap(mask, path);
    }
    assert(best != INF);
    cout << best;
    if (show) {
      int i = 0;
      for (int j = 0; j < len; j++) {
        int h = j + 1 == len ? n - i : ((cut >> j & 1) ? b : a);
        Pick p;
        value(i, h, &p);
        cout << " " << h;
        for (int v : p)
          cout << " " << v;
        i += h;
      }
      assert(i == n);
    }
    cout << "\n";
  }
};
int main() {
  int n, count, show;
  while (cin >> n >> count >> show) {
    assert(n > 0 && n < 65536);
    Stream S(n);
    for (int i = 0; i < count; i++) {
      int a, b;
      cin >> a >> b;
      assert(0 < a && a < b && b <= n);
      S.solve(a, b, show);
    }
    cout.flush();
  }
}
