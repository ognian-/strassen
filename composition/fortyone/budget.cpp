// Each face of the signed order subdivision has a linear margin
// against the best score available on the two coordinate axes.
#include <algorithm>
#include <array>
#include <cassert>
#include <gmpxx.h>
#include <iostream>
#include <vector>
using namespace std;
using Z = mpz_class;
using Row = array<Z, 3>;
struct Vertex {
  Z u, v, d;
  bool good;
};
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
  Z low = 2, high = 1;
  Row axis{};
  for (auto &[a, b, c] : cuts)
    for (int j = 0; j < 2; j++) {
      Z d = j ? c : b, t = -a;
      if (d < 0) {
        d = -d;
        t = -t;
      }
      if (!d || t < 0 || t > d)
        continue;
      Z u = j ? 0 : t, v = j ? t : 0;
      auto [k, l] = score(u, v, d);
      if (eval[k] * high < eval[l] * low) {
        low = eval[k];
        high = eval[l];
        axis = {u, v, d};
      }
    }
  vector<vector<Vertex>> lines(n);
  int strict = 0;
  for (int i = 0; i < n; i++)
    for (int j = 0; j < i; j++) {
      auto &[a, b, c] = cuts[i];
      auto &[x, y, z] = cuts[j];
      Z d = b * z - c * y;
      if (!d)
        continue;
      Z u = c * x - a * z, v = a * y - b * x;
      if (d < 0) {
        d = -d;
        u = -u;
        v = -v;
      }
      if (u < 0 || v < 0 || u > d || v > d)
        continue;
      auto [k, l] = score(u, v, d);
      bool wins = eval[k] * high < eval[l] * low;
      strict += wins;
      for (int q : {i, j})
        lines[q].push_back({u, v, d, wins});
    }
  mpq_class best = 3;
  Row edge{}, winner{};
  for (auto &L : lines) {
    sort(L.begin(), L.end(), [](auto &a, auto &b) {
      Z t = (a.u + a.v) * b.d - (b.u + b.v) * a.d;
      if (t != 0)
        return t < 0;
      return a.u * b.d < b.u * a.d;
    });
    for (int j = 1; j < (int)L.size(); j++) {
      auto &a = L[j - 1], &b = L[j];
      if (a.good || !b.good)
        continue;
      if ((a.u + a.v) * best.get_den() >= best.get_num() * a.d)
        break;
      Z u = a.u + b.u, v = a.v + b.v, d = a.d + b.d;
      auto [i, k] = score(u, v, d);
      auto sign = [&](int j) {
        auto &[x, y, z] = bank[j];
        return x * d + y * u + z * v < 0 ? -1 : 1;
      };
      Z x = high * sign(i), y = low * sign(k);
      auto margin = [&](Vertex &p) -> Z {
        auto &[r, s, t] = bank[i];
        auto &[h, g, w] = bank[k];
        return x * (r * p.d + s * p.u + t * p.v) -
               y * (h * p.d + g * p.u + w * p.v);
      };
      Z A = margin(a), B = margin(b);
      assert(A >= 0 && B < 0);
      Row r{A * b.u - B * a.u, A * b.v - B * a.v, A * b.d - B * a.d};
      mpq_class f(r[0] + r[1], r[2]);
      f.canonicalize();
      if (f < best) {
        best = f;
        edge = r;
        winner = {b.u, b.v, b.d};
      }
    }
  }
  assert((strict == 0) == (best == 3));
  cout << low << " " << high << " " << strict << " ";
  for (auto &r : {axis, edge, winner})
    for (auto &t : r)
      cout << t << " ";
  cout << endl;
}
