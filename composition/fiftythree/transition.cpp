// Check every destination of a hole left by the two-origin path test.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
constexpr int N = 248, D = 512, W = N * D;
using word = uint64_t;
struct mask {
  word u[4];
  bool meet(const mask &v) {
    word z = 0;
    for (int i = 0; i < 4; i++) {
      u[i] &= v.u[i];
      z |= u[i];
    }
    return z;
  }
};
mask answer[D][25];
int T[N * 9], ok[D][D];
struct path {
  int state, value, depth;
};
int head[N], prevId[W + 10], seen[W], serial = 0;
path Q[W + 10];
int test(int x, int s, int t, int &context, int &group, int &station) {
  ++serial;
  fill(head, head + N, -1);
  int len = 0;
  for (auto [i, u] : {pair{s, 0}, pair{t, x}}) {
    Q[len++] = {i, u, -2};
    for (int e : {1, 8})
      Q[len++] = {T[i * 9 + e], u | (1 << e), -1};
  }
  for (int i : {1, 2, 4, 5}) {
    int a = Q[i].state * 9 + (i == 1 || i == 4 ? 8 : 1);
    int y = Q[i].value | 258;
    Q[len++] = {T[a], y, 0};
    seen[T[a] * D + y] = serial;
  }
  for (int h = 0; h < len; h++) {
    auto [k, y, d] = Q[h];
    station = k;
    int p = prevId[h] = head[k];
    head[k] = h;
    if (p >= 0) {
      if ((context = ok[y][Q[p].value]) >= 0) {
        group = 2;
        return d;
      }
      if (prevId[p] >= 0)
        for (int c = 0; c < 25; c++) {
          auto m = answer[y][c];
          group = 1;
          for (int l = p; l != -1; l = prevId[l]) {
            group++;
            if (!m.meet(answer[Q[l].value][c])) {
              context = c;
              return d;
            }
          }
        }
    }
    if (d < 0)
      continue;
    for (int j = 0; j < 9; j++) {
      int b = T[k * 9 + j], v = y | (1 << j), id = b * D + v;
      if (seen[id] == serial)
        continue;
      seen[id] = serial;
      assert(len < W + 10);
      Q[len++] = {b, v, d + 1};
    }
  }
  return 1024;
}
int main() {
  int y;
  cin >> y;
  for (auto &v : T)
    cin >> v;
  for (auto &r : answer)
    for (auto &m : r)
      for (auto &v : m.u)
        cin >> v;
  assert(cin);
  for (int i = 0; i < D; i++)
    for (int j = 0; j < D; j++) {
      ok[i][j] = -1;
      for (int c = 0; c < 25; c++) {
        auto m = answer[i][c];
        if (!m.meet(answer[j][c])) {
          ok[i][j] = c;
          break;
        }
      }
    }
  int s, t, a;
  map<array<int, 3>, array<int, 7>> hist;
  while (cin >> s >> t >> a) {
    int saved = T[a];
    for (int z = 0; z < N; z++) {
      if (z == saved)
        continue;
      T[a] = z;
      int c = -1, g = -1, k = -1;
      int d = test(y, s, t, c, g, k);
      assert(d != 1024);
      auto &v = hist[{max(d, 0), c, g}];
      if (!v[0])
        v = {0, s, t, a / 9, a % 9, z, k};
      v[0]++;
    }
    T[a] = saved;
  }
  for (auto &[key, v] : hist) {
    for (int x : key)
      cout << x << " ";
    for (int x : v)
      cout << x << " ";
    cout << "\n";
  }
}
