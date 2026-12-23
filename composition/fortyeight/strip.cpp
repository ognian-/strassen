// On a segment of the signed order subdivision the comparison with
// the chosen moving axis is a homogeneous quadratic inequality.
#include <algorithm>
#include <array>
#include <cassert>
#include <gmpxx.h>
#include <iostream>
#include <vector>
using namespace std;
using Z = mpz_class;
using Row = array<Z, 3>;
int main() {
  int m, n;
  cin >> m >> n;
  vector<Row> bank(m), cuts(n);
  for (auto *p : {&bank, &cuts})
    for (auto &r : *p)
      for (auto &z : r)
        cin >> z;
  vector<Z> eval(m);
  vector<int> idx(m);
  auto score = [&](Z u, Z v, Z d) {
    for (int j = 0; j < m; j++) {
      idx[j] = j;
      auto &[a, b, c] = bank[j];
      eval[j] = abs(a * d + b * u + c * v);
    }
    auto cmp = [&](int i, int j) { return eval[i] < eval[j]; };
    nth_element(idx.begin(), idx.end() - 5, idx.end(), cmp);
    int k = idx[m - 5], l = *max_element(idx.end() - 5, idx.end(), cmp);
    assert(eval[l] > 0);
    return pair(k, l);
  };

  int which;
  Z T, D;
  cin >> which >> T >> D;
  assert(which);
  vector<Row> active;
  for (auto &[a, b, c] : cuts) {
    Z x = a * D, z = x + c * T;
    if (min({x, Z(x + b * T), z, Z(z + b * T)}) <= 0 &&
        max({x, Z(x + b * T), z, Z(z + b * T)}) >= 0)
      active.push_back({a, b, c});
  }
  active.push_back({0, 1, 0});
  active.push_back({0, 0, 1});
  n = active.size();
  for (int i = 0; i < n; ++i) {
    auto [a, b, c] = active[i];
    Z z = which ? c : b;
    if (z < 0) {
      z = -z;
      a = -a;
    }
    if (z > 0 && a < 0 && -a * D < z * T)
      active.push_back({a, z, z});
  }
  active.push_back({-T, D, D});
  int tested = 0, bad = 0;
  Row fail{}, lower{};
  auto earlier = [](const Row &p, const Row &q) {
    return q[2] == 0 || (p[0] + p[1]) * q[2] < (q[0] + q[1]) * p[2];
  };
  auto forms = [&](Row p, bool axis) {
    auto [u, v, d] = p;
    if (axis) {
      v += u;
      u = 0;
    }
    auto [i, j] = score(u, v, d);
    auto get = [&](int k) {
      auto r = bank[k];
      if (axis)
        r[1] = r[2];
      if (r[0] * d + r[1] * u + r[2] * v < 0)
        for (auto &h : r)
          h = -h;
      return r;
    };
    return make_pair(get(i), get(j));
  };
  auto val = [](const Row &r, const Row &p) -> Z {
    return r[0] * p[2] + r[1] * p[0] + r[2] * p[1];
  };
  for (int i = 0; i < n; i++) {
    auto [a, b, c] = active[i];
    if (b == c)
      continue;
    vector<Row> points;
    for (auto &[x, y, z] : active) {
      Z d = b * z - c * y, u = c * x - a * z, v = a * y - b * x;
      if (d < 0) {
        u = -u;
        v = -v;
        d = -d;
      }
      if (d > 0 && u >= 0 && v >= 0 && (u + v) * D <= d * T)
        points.push_back({u, v, d});
    }
    auto cmp = [](const Row &p, const Row &q) {
      return (p[0] + p[1]) * q[2] < (q[0] + q[1]) * p[2];
    };
    sort(points.begin(), points.end(), cmp);
    for (int j = 1; j < int(points.size()); j++) {
      auto p = points[j - 1], q = points[j];
      if (!cmp(p, q))
        continue;
      Row m = {p[0] + q[0], p[1] + q[1], p[2] + q[2]};
      auto [A, B] = forms(m, false);
      auto [C, E] = forms(m, true);
      auto diff = [&](Row &u, Row &v) -> Z {
        return val(A, u) * val(E, v) - val(B, u) * val(C, v);
      };
      Z l = diff(p, p), r = diff(q, q), h = diff(p, q) + diff(q, p);
      tested++;
      if (l < 0 || r < 0 || (h < 0 && h * h > 4 * l * r)) {
        bad++;
        // Find an interior negative point even at an endpoint zero.
        Row w = q;
        if (l < 0)
          w = p;
        else if (r >= 0) {
          if (r > 0)
            for (int t = 0; t < 3; t++)
              w[t] = 2 * r * p[t] - h * q[t];
          else if (l > 0)
            for (int t = 0; t < 3; t++)
              w[t] = 2 * l * q[t] - h * p[t];
          else
            w = m;
        }
        assert(diff(w, w) < 0);
        // Keep a dyadic bracket in the affine segment [p,w].
        if (lower[2] && !earlier(p, fail))
          continue;
        Row a = p, z = w;
        if (l >= 0) {
          int L = 0, R = 1 << 18;
          for (int k = 0; k < 18; k++) {
            int M = (L + R) / 2;
            Row v;
            for (int t = 0; t < 3; t++)
              v[t] = ((1 << 18) - M) * p[t] * w[2] + M * w[t] * p[2];
            if (diff(v, v) < 0) {
              R = M;
              z = v;
            } else {
              L = M;
              a = v;
            }
          }
        }
        if (earlier(a, lower))
          lower = a;
        if (earlier(z, fail))
          fail = z;
      }
    }
  }
  cout << n << " " << tested << " " << bad << " " << fail[0] << " " << fail[1]
       << " " << fail[2] << " " << lower[0] + lower[1] << " " << lower[2]
       << endl;
}
