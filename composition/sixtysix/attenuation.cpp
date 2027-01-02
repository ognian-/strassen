#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
struct point {
  int cost, x, y;
  array<int, 13> z;
};
vector<point> p;
array<int, 7> b;
int budget;
long long chk = 0, allq = 0;
int area(int i, int j, int k) {
  auto &u = p[b[i]], &v = p[b[j]], &w = p[b[k]];
  return (v.x - u.x) * (w.y - u.y) - (v.y - u.y) * (w.x - u.x);
}
set<array<int, 7>> small, vert;
int C[13][13];
void test() {
  ++allq;
  int j = 1;
  while (j < 7 && p[b[j]].x == p[b[0]].x && p[b[j]].y == p[b[0]].y)
    j++;
  if (j >= 5)
    return;
  int h = j + 1;
  while (h < 7 && area(0, j, h) == 0)
    h++;
  if (h == 7) {
    if (p[b[0]].x * p[b[j]].y == p[b[j]].x * p[b[0]].y)
      return;
    vert.insert(b);
    return;
  }
  int d = area(0, j, h);
  bool all = true;
  for (int k = 1; k < 7; k++)
    if (k != j && k != h) {
      int a = area(j, h, k), u = area(h, 0, k), v = area(0, j, k);
      int w[13] = {}, r = -1;
      for (int t = 0; t < 13; t++) {
        w[t] = d * p[b[k]].z[t] - a * p[b[0]].z[t] - u * p[b[j]].z[t] -
               v * p[b[h]].z[t];
        if (w[t])
          r = t;
      }
      if (r < 0)
        continue;
      all = false;
      bool pos = false, neg = false;
      for (int m = 0; m <= r; m++) {
        int val = 0;
        for (int l = 0; l <= m; l++)
          val += w[l] * C[r - l][m - l];
        pos |= val > 0;
        neg |= val < 0;
      }
      if (!pos || !neg)
        return;
    }
  if (all)
    return;
  ++chk;
  array<int, 7> f;
  for (int i = 0; i < 7; i++) {
    f[i] = p[b[i]].x * 32 + p[b[i]].y;
    for (int t = 0; t < i; t++)
      if (b[t] != b[i] && f[t] == f[i])
        return;
  }
  sort(f.begin(), f.end());
  small.insert(f);
}
void gen(int i, int a, int left, int positives) {
  if (i == 7) {
    if (positives >= 3)
      test();
    return;
  }
  for (int j = a; j < (int)p.size(); j++) {
    if (p[j].cost * (7 - i) > left)
      break;
    if (i >= 3 && b[i - 3] == j)
      continue;
    b[i] = j;
    gen(i + 1, j, left - p[j].cost,
        positives + (p[j].x + 2 * p[j].y < p[j].cost));
  }
}
int main() {
  for (int i = 0; i <= 12; i++) {
    C[i][0] = 1;
    for (int j = 1; j <= i; j++)
      C[i][j] = C[i - 1][j - 1] + C[i - 1][j];
  }
  cin >> budget;
  point u;
  while (cin >> u.cost >> u.x >> u.y) {
    for (auto &z : u.z)
      cin >> z;
    p.push_back(u);
  }
  gen(0, 0, budget, 0);
  cerr << allq << " " << chk << " " << small.size() << " " << vert.size()
       << endl;
  for (auto f : small) {
    cout << "M";
    for (int i : f)
      cout << " " << i;
    cout << endl;
  }
  for (auto f : vert) {
    cout << "V";
    for (int i : f)
      cout << " " << i;
    cout << endl;
  }
}
