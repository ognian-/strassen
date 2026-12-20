// Necessary delay inequalities and constructive IX prefix search.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Z = long long;
using Row = array<Z, 12>; // even, odd, R_0, eight singleton rows, extra
Row cost[1024][11];
Row operator+(Row a, const Row &b) {
  for (int i = 0; i < 12; i++)
    a[i] += b[i];
  return a;
}
Row operator-(Row a, const Row &b) {
  for (int i = 0; i < 12; i++)
    a[i] -= b[i];
  return a;
}
Row bill(int mask, const vector<int> &p, int begin, int omit) {
  Row r{};
  for (int i = begin; i < int(p.size()); i++)
    if (i != omit) {
      r = r + cost[mask][p[i]];
      mask |= 1 << p[i];
    }
  return r + cost[mask][10];
}
int bound[2] = {1000000, 1000000};
int attempts[2] = {};
vector<int> witness[2];
// Minimum parity-blind continuation charging the cube and edit alone.
Row blind(int mask) {
  static bool seen[1024];
  static Row tab[1024];
  if (seen[mask])
    return tab[mask];
  seen[mask] = true;
  Row r = cost[mask][10];
  assert(r[0] == r[1]);
  if (__builtin_popcount(mask & 255) < 7)
    for (int h = 0; h < 8; h++)
      if (!(mask >> h & 1)) {
        Row q = cost[mask][h] + blind(mask | (1 << h));
        if (q[0] + q[8] < r[0] + r[8])
          r = q;
      }
  return tab[mask] = r;
}
// A simplex tableau proposes multipliers. Only exact integer sums
// enter the lower bound. Degeneracy and early exit may weaken it.
int combine(const vector<Row> &inequalities, int side) {
  constexpr int K = 9;
  int ids[K] = {2, 3, 4, 5, 6, 7, 9, 10, 11};
  int m = inequalities.size();
  double a[K + 1][128] = {};
  assert(m + K + 1 <= 128);
  int basis[K];
  for (int j = 0; j < K; j++) {
    basis[j] = m + j;
    a[j][m + j] = a[j][m + K] = 1;
  }
  for (int i = 0; i < m; i++) {
    auto &d = inequalities[i];
    for (int j = 0; j < K; j++)
      a[j][i] = -d[ids[j]];
    a[K][i] = -(d[side] + d[8]);
  }
  int result = 0;
  auto exact = [&](int ray) {
    __int128 credit[K] = {}, gain = 0;
    for (int j = 0; j <= K; j++) {
      int i = j < K ? basis[j] : ray;
      if (i < 0 || i >= m)
        continue;
      double y = j == K ? 1 : (ray >= 0 ? -a[j][ray] : a[j][K + m]);
      if (!(y > 0))
        continue;
      Z w = Z(min(y, 1000.) * 1e10 + 0.5);
      auto &d = inequalities[i];
      gain += (__int128)w * (d[side] + d[8]);
      for (int l = 0; l < K; l++)
        credit[l] -= (__int128)w * d[ids[l]];
    }
    __int128 den = max<__int128>(1, *max_element(credit, credit + K));
    if (gain > 0)
      result = max(result, int(min<__int128>(1000000, (gain + den - 1) / den)));
  };
  for (int it = 0; it < 40; it++) {
    int c = min_element(a[K], a[K] + m + K) - a[K];
    if (a[K][c] > -1e-7)
      break;
    int r = -1;
    for (int j = 0; j < K; j++)
      if (a[j][c] > 1e-9 &&
          (r < 0 || a[j][K + m] * a[r][c] < a[r][K + m] * a[j][c]))
        r = j;
    if (r < 0) {
      exact(c);
      break;
    }
    basis[r] = c;
    double v = a[r][c];
    for (int j = 0; j <= K + m; j++)
      a[r][j] /= v;
    for (int j = 0; j <= K; j++)
      if (j != r) {
        v = a[j][c];
        if (v)
          for (int l = 0; l <= K + m; l++)
            a[j][l] -= v * a[r][l];
      }
  }
  exact(-1);
  return result;
}

void lower(vector<int> p) {
  int m = p.size(), mask = 0;
  vector<vector<int>> hits(m);
  vector<Row> stops;
  vector<vector<Row>> diff;
  bool extra = true;
  Row total = bill(0, p, 0, -1);
  if (total[0] == total[1])
    return;
  for (int i = 0; i < m; i++) {
    int x = p[i];
    if (x < 8)
      hits[i].push_back(3 + x);
    if (extra && (x == 5 || x >= 8)) {
      hits[i].push_back(11);
      extra = false;
    }
    Row d = bill(mask, p, i, -1) - bill(mask, p, i, i);
    stops.push_back(bill(mask, p, i, -1) - blind(mask));
    if (x < 8)
      assert(d[0] - d[1] == total[0] - total[1]);
    diff.push_back({d});
    for (int k = i + 1; k < m; k++) {
      auto q = p;
      rotate(q.begin() + i, q.begin() + i + 1, q.begin() + k + 1);
      diff.back().push_back(total - bill(0, q, 0, -1));
    }
    mask |= 1 << x;
  }
  vector<Row> eq = stops;
  for (auto &d : eq) {
    d[0]++;
    d[1]++;
  }
  for (int i = 0; i < m; i++)
    for (int k = 0; k < int(diff[i].size()); k++) {
      Row d = diff[i][k];
      if (!k && p[i] < 8) {
        d[0]++;
        d[1]++;
      }
      eq.push_back(d);
    }
  for (int i = 0; i < m; i++)
    for (int j = i + 2; j < m; j++) {
      auto q = p;
      rotate(q.begin() + i, q.begin() + j, q.begin() + j + 1);
      eq.push_back(total - bill(0, q, 0, -1));
    }
  for (int side = 0; side < 2; side++) {
    attempts[side]++;
    int b[10] = {};
    for (int i = m - 1; i >= 0; i--) {
      for (int a = 0; a < int(diff[i].size()); a++) {
        Row d = diff[i][a];
        // R0 cannot gain from deleting a test that it passes.
        assert(d[2] >= 0);
        Z delta = d[side] + d[8] + (a == 0 && p[i] < 8);
        for (int j = i + 1; j < m; j++) {
          Z price = 1000000000;
          for (int h : hits[j])
            price = min(price, d[h]);
          assert(price >= 0);
          delta += b[j] * price;
        }
        Z gain = 0;
        // The edit R32 is fixed and is already included in delta.
        for (int h : hits[i])
          if (h != 8)
            gain = max(gain, -d[h]);
        if (delta > 0)
          b[i] = max<Z>(b[i], gain ? min(1000000LL, (delta + gain - 1) / gain)
                                   : 1000000);
      }
      if (b[i] >= bound[side])
        break;
    }
    int n = accumulate(b, b + m, 0);
    for (auto d : stops) {
      Z delta = d[side] + d[8] + 1, gain = 0;
      for (int j = 2; j < 12; j++)
        if (j != 8)
          gain = max(gain, -d[j]);
      if (delta > 0)
        n = max<Z>(n,
                   gain ? min(1000000LL, (delta + gain - 1) / gain) : 1000000);
    }
    if (n < bound[side])
      n = max(n, combine(eq, side));
    if (n < bound[side]) {
      bound[side] = n;
      witness[side] = p;
    }
  }
}
// Construct a short admissible history in the frozen alphabet.
// At each suffix choose the least count that makes its chosen first
// test optimal for both parities, before and after the edit.
Z weight[12], memo[1024];
int stamp[1024], iter;
Z dp(int mask) {
  if (stamp[mask] == iter)
    return memo[mask];
  stamp[mask] = iter;
  Z best =
      inner_product(cost[mask][10].begin(), cost[mask][10].end(), weight, 0LL);
  for (int i = 0; i < 10; i++)
    if (!(mask >> i & 1)) {
      if (i >= 8 && (mask & (32 + 256 + 512)))
        continue;
      Z pay = inner_product(cost[mask][i].begin(), cost[mask][i].end(), weight,
                            0LL);
      best = min(best, pay + dp(mask | 1 << i));
    }
  return memo[mask] = best;
}
bool ok(int mask, int x, int n) {
  weight[3 + x] = n;
  for (int side : {0, 1})
    for (int edit : {0, 1}) {
      iter++;
      weight[0] = !side;
      weight[1] = side;
      weight[8] = edit;
      Z q = dp(mask);
      Z v = inner_product(cost[mask][x].begin(), cost[mask][x].end(), weight,
                          0LL);
      if (q != v + dp(mask | 1 << x))
        return false;
    }
  return true;
}
void construct(vector<int> p) {
  int mask = 255 ^ 32;
  fill(weight, weight + 12, 0);
  weight[2] = 3;
  weight[11] = 4;
  int sum = 7;
  for (int i = 6; i >= 0; i--) {
    int x = p[i];
    mask ^= 1 << x;
    int l = -1, h = 0;
    while (h + sum <= 404 && !ok(mask, x, h)) {
      l = h;
      h = 2 * h + 1;
    }
    h = min(h, 404 - sum);
    if (!ok(mask, x, h))
      return;
    while (h > l + 1) {
      int m = (l + h) / 2;
      if (ok(mask, x, m))
        h = m;
      else
        l = m;
    }
    weight[3 + x] = h;
    sum += h;
  }
  weight[8] = 0;
  cout << sum;
  for (int i = 2; i < 12; i++)
    cout << " " << weight[i];
  cout << endl;
}
int main() {
  for (auto &r : cost)
    for (auto &c : r)
      for (auto &v : c)
        cin >> v;
  assert(cin);
  vector<int> p{0, 1, 2, 3, 4, 5, 6, 7};
  do {
    lower(p);
    for (int j = 0; j < 8; j++) {
      for (int x : {8, 9}) {
        auto w = p;
        w.insert(w.begin() + j, x);
        lower(w);
      }
      if (p[j] == 5)
        break;
    }
  } while (next_permutation(p.begin(), p.end()));
  for (int i = 0; i < 2; i++) {
    cout << attempts[i] << " " << bound[i];
    for (int x : witness[i])
      cout << " " << x;
    cout << endl;
  }
  vector<int> u{0, 1, 2, 3, 4, 6, 7};
  do {
    construct(u);
  } while (next_permutation(u.begin(), u.end()));
}
