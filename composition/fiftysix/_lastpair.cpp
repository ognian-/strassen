// Maximal minors and component assignments at two unequal marks.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <numeric>
#include <vector>

#include <iostream>
#include <set>
using namespace std;
using P = array<int, 6>;
using T = pair<int, int>;
int p;
int V[5][15];
P M[1 << 15];
int rk[1 << 15];
int L = (1 << 14), ALL = L - 1;
int f(int x, int y) { return popcount(unsigned(x & y)) % 2 ? -1 : 1; }
int size(int x) { return popcount(unsigned(x)); }
long long eval(P m, T q) {
  auto [a, b] = q;
  long long x = 0, y = 1;
  for (int k = 0; k <= p; k++) {
    x = x * b + m[k] * y;
    y *= a;
  }
  return x;
}
// All rational specializations greater than one, with 121 a generic probe.
set<T> locate() {
  set<T> out{{121, 1}};
  M[0] = {1};
  for (int s = 1; s < 2 * L; s++) {
    int n = size(s);
    if (n > p)
      continue;
    P m = {};
    int sign = n % 2 ? 1 : -1;
    for (int t = s; t; t &= t - 1) {
      int i = t & -t;
      int x = V[n - 1][countr_zero(unsigned(i))];
      int shift = abs(x) - 1;
      for (int j = 0; j < n; j++)
        m[j + shift] += sign * (x > 0 ? 1 : -1) * M[s ^ i][j];
      sign = -sign;
    }
    M[s] = m;
    if (n < p)
      continue;
    int i = 0, j = n;
    while (i < j && !m[i])
      i++;
    while (i < j && !m[j])
      j--;
    if (i == j)
      continue;
    // F(t) = -t V(-1/t) on the fourteen non-target columns.
    if (p == 3 && !(s & L)) {
      for (int a = 1; a <= abs(m[i]); a++)
        for (int b = a + 1; b <= abs(m[j]); b++)
          if (m[i] % a == 0 && m[j] % b == 0 && gcd(a, b) == 1 &&
              !eval(m, {-a, b}))
            out.emplace(b, a);
    }
    for (int a = 2; a <= abs(m[i]); a++)
      if (m[i] % a == 0)
        for (int b = 1; b < a && b <= abs(m[j]); b++)
          if (m[j] % b == 0 && gcd(a, b) == 1 && !eval(m, {a, b}))
            out.emplace(a, b);
  }
  return out;
}
// Recover independent subsets by downward closure, then every subset rank.
void ranks(T q) {
  fill_n(rk, 2 * L, 0);
  for (int s = 0; s < 2 * L; s++)
    if (size(s) == p && eval(M[s], q))
      rk[s] = p;
  for (int s = 2 * L - 1; s; s--)
    if (rk[s] == size(s))
      for (int t = s; t; t &= t - 1)
        rk[s ^ (t & -t)] = rk[s] - 1;
  for (int s = 1; s < 2 * L; s++)
    if (!rk[s])
      for (int t = s; t; t &= t - 1)
        rk[s] = max(rk[s], rk[s ^ (t & -t)]);
  assert(rk[2 * L - 1] == p);
}
// The last bit labels the target.  Conics must permit five distinct points.
bool valid(int s, int d, int r) {
  int n = size(s);
  int k = rk[s | L];
  if (k > n - d + 1 || rk[s] < k)
    return false;
  int cls = 0;
  for (int t = s; t; t &= t - 1) {
    int i = t & -t;
    if (rk[(s ^ i) | L] < k)
      return false;
    if (r == 1)
      continue;
    if (rk[s ^ i] < k)
      return false;
    bool distinct = true;
    for (int u = t ^ i; u; u &= u - 1) {
      int j = u & -u;
      if (r == 3 && rk[s ^ i ^ j] < rk[(s ^ i ^ j) | L])
        return false;
      if (rk[(s ^ i ^ j) | L] < k)
        distinct = false;
    }
    cls += distinct;
  }
  if (d == 3 && cls < 5)
    return false;
  return true;
}
bool ok[5][1 << 14];
vector<int> scal;
int g[5], idx[1 << 14];
long long countok[5];
void visit(int pos, int start, int mask) {
  int n = size(mask);
  if (pos == 5) {
    countok[0]++;
    cout << "S ";
    for (auto x : g)
      cout << x << " ";
    cout << 0 << "\n";
    return;
  }
  if (p != 3 && pos == 3 && ok[1][mask]) {
    countok[1]++;
    cout << "S " << g[0] << " " << g[1] << " " << g[2] << " " << mask << "\n";
  }
  if (p == 5) {
    if (pos == 3 && ok[2][mask])
      countok[2]++;
    if (pos == 2 && ok[3][mask])
      countok[3]++;
    if (pos == 1 && n >= 10)
      for (int t = mask; t; t = (t - 1) & mask)
        if (t < (mask ^ t) && ok[1][t] && ok[1][mask ^ t]) {
          countok[4]++;
          break;
        }
  }
  if (n <= 10) {
    for (int s = mask; s; s = (s - 1) & mask)
      if (idx[s] >= start && n - size(s) >= 2 * (4 - pos)) {
        g[pos] = s;
        visit(pos + 1, idx[s] + 1, mask ^ s);
      }
    return;
  }
  for (unsigned i = start; i < scal.size(); i++) {
    int s = scal[i];
    if (s & ~mask)
      continue;
    if (size(s) > n - 2 * (4 - pos))
      break;
    g[pos] = s;
    visit(pos + 1, i + 1, mask ^ s);
  }
}
void run(T q) {
  ranks(q);
  scal.clear();
  int bases = 0;
  for (int s = 0; s < 2 * L; s++)
    if (size(s) == p && rk[s] == p)
      bases++;
  cout << "V " << q.first << " " << q.second << " " << bases << "\n";
  for (int s = 0; s < L; s++) {
    int n = size(s);
    bool too_many = false;
    if (p == 3 && n >= 3 && n <= 6) {
      for (int t = s; t; t = (t - 1) & s)
        if (size(t) == 3 && eval(M[t], {-q.second, q.first})) {
          too_many = true;
          break;
        }
    }
    if (!too_many && n >= 2 && n <= 6 && valid(s, 1, 1))
      scal.push_back(s);
    ok[1][s] = n >= 5 && n <= 8 && valid(s, 3, 2);
    ok[2][s] = n >= 6 && n <= 8 && valid(s, 4, 2);
    ok[3][s] = n >= 7 && n <= 10 && valid(s, 5, 3);
  }
  for (int s = 1; s < L; s++)
    for (int t = s; t; t &= t - 1)
      for (int j = 1; j <= 3; j++)
        ok[j][s] |= ok[j][s ^ (t & -t)];
  sort(scal.begin(), scal.end(), [](int a, int b) {
    return size(a) == size(b) ? a < b : size(a) < size(b);
  });
  fill_n(countok, 5, 0);
  fill_n(idx, L, -1);
  for (unsigned i = 0; i < scal.size(); i++)
    idx[scal[i]] = i;
  visit(0, 0, ALL);
  cout << q.first << "/" << q.second;
  for (auto i : countok)
    cout << " " << i;
  cout << "\n";
}
int main() {
  int i;
  while (cin >> p >> i) {
    for (int j = 0; j < p; j++) {
      int a, b;
      cin >> a >> b;
      for (int y = 1; y < 15; y++) {
        int z = y < 8 ? y : y + 1;
        V[j][y - 1] = f(a, z) == f(b | 8, z) ? f(a, z) : 2 * f(a, z);
      }
      V[j][14] = 1;
    }
    cout << "L " << i << "\n";
    for (auto q : locate())
      run(q);
  }
}
