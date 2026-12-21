// Exact endpoint lower bounds. The endpoint at 1024 is stored by its
// affine coefficients. Every comparison checks interval separation or
// equality of the three integer coefficients.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Z = __int128_t;
constexpr int N = 14, P = 1 << 14, R = 20;
struct Form {
  int a, b, c;
  Form operator+(Form q) const { return {a + q.a, b + q.b, c + q.c}; }
  Form operator-(Form q) const { return {a - q.a, b - q.b, c - q.c}; }
};
Z scale, X, Y;
Z score(Form q) { return q.a * scale + q.b * X + q.c * Y; }
bool less0(Form a, Form b) {
  if (a.a == b.a && a.b == b.b && a.c == b.c)
    return false;
  Z x = score(a) - score(b);
  assert(x > 1000000000 || x < -1000000000);
  return x < 0;
}
Form at(Form q, int t) {
  if (t == 0)
    return {q.a + q.b + q.c, 0, 0};
  if (t == 2)
    return {q.a, 0, 0};
  return q;
}
using Group = array<Form, R>;
Group edges[P][N], suffix[P][3];
long long flags[2][P];
int weights[R][16];
int owner[R], degree[16];
using Src = array<int, 16>;
struct Query {
  int stage, lo, hi, first, part;
  vector<int> columns;
  Form best;
  int len, path[N], witness[N];
  long long visits = 0;
  Form lower(int mask, const Group &paid) {
    Form worst = {};
    for (int col : columns) {
      for (int t : {lo, hi}) {
        auto q = at(paid[col], t) + suffix[mask][t][col] - suffix[0][t][col];
        if (less0(worst, q))
          worst = q;
      }
    }
    return worst;
  }
  void walk(int mask, int h, const Group &paid, Form value) {
    visits++;
    if ((stage == 1 || flags[0][mask] == flags[0][P - 1]) &&
        (stage == 0 || flags[1][mask] == flags[1][P - 1])) {
      best = value;
      len = h;
      copy(path, path + h, witness);
      return;
    }
    array<pair<Form, int>, N> options;
    int count = 0;
    for (int j = 0; j < N; j++)
      if (!(mask >> j & 1)) {
        Group row = {};
        for (int col : columns)
          row[col] = paid[col] + edges[mask][j][col];
        auto z = lower(mask | (1 << j), row);
        if (less0(z, best))
          options[count++] = {z, j};
      }
    sort(options.begin(), options.begin() + count, [](auto x, auto y) {
      if (less0(x.first, y.first))
        return true;
      if (less0(y.first, x.first))
        return false;
      return x.second < y.second;
    });
    for (int k = 0; k < count; k++) {
      auto [cost, j] = options[k];
      if (!less0(cost, best))
        break;
      Group row = {};
      for (int col : columns)
        row[col] = paid[col] + edges[mask][j][col];
      path[h] = j;
      walk(mask | (1 << j), h + 1, row, cost);
    }
  }
  void solve() {
    for (int c = 0; c < R; c++)
      if ((owner[c] == stage || stage == 2) && (part >> (c % 4) & 1))
        columns.push_back(c);
    assert(!columns.empty());
    best = {100000000, 0, 0};
    path[0] = first;
    Group initial = edges[0][first];
    walk(1 << first, 1, initial, lower(1 << first, initial));
    assert(best.a != 100000000);
    cout << stage << " " << part << " " << lo << " " << hi << " " << first
         << " " << visits << " " << best.a << " " << best.b << " " << best.c;
    for (int i = 0; i < len; i++)
      cout << " " << witness[i];
    cout << "\n";
  }
};
Z read() {
  string s;
  cin >> s;
  Z t = 0;
  for (char h : s)
    t = t * 10 + h - '0';
  return t;
}
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  scale = read();
  X = read();
  Y = read();
  for (int j = 0; j < 16; j++)
    cin >> degree[j];
  for (int c = 0; c < R; c++) {
    cin >> owner[c];
    for (int j = 0; j < 16; j++)
      cin >> weights[c][j];
  }
  for (int stage = 0; stage < 2; stage++) {
    for (int j = 0; j < N; j++)
      cin >> flags[stage][1 << j];
    for (int mask = 1; mask < P; mask++)
      flags[stage][mask] =
          flags[stage][mask & (mask - 1)] | flags[stage][mask & -mask];
    for (int mask = 0; mask < P; mask++)
      for (int j = 0; j < N; j++)
        if (!(mask >> j & 1)) {
          Src raw;
          for (auto &v : raw)
            cin >> v;
          for (int c = 0; c < R; c++)
            if (owner[c] == stage) {
              int w[3] = {};
              for (int i = 0; i < 16; i++)
                w[degree[i]] += raw[i] * weights[c][i];
              edges[mask][j][c] = {w[0], w[1], w[2]};
            }
        }
  }
  assert(cin);
  for (int mask = P - 2; mask >= 0; mask--) {
    bool init = true;
    for (int j = 0; j < N; j++)
      if (!(mask >> j & 1)) {
        for (int t = 0; t < 3; t++)
          for (int c = 0; c < R; c++) {
            Form w = suffix[mask | (1 << j)][t][c] + at(edges[mask][j][c], t);
            auto &q = suffix[mask][t][c];
            if (init || less0(w, q))
              q = w;
          }
        init = false;
      }
  }
  for (auto [lo, hi] : vector<pair<int, int>>{{0, 1}, {0, 2}, {1, 2}}) {
    for (int s = 0; s < 3; s++)
      for (int k = 1; k < 16; k++)
        for (int first = 0; first < N; first++) {
          Query q = {s, lo, hi, first, k};
          q.solve();
        }
  }
}
