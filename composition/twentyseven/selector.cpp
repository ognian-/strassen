// Price a physical write, an instruction, and an optional frame selector.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
struct Vec {
  unsigned a, b;
  void plus(Vec v) {
    unsigned z = ~(a | b), t = ~(v.a | v.b);
    unsigned x = (z & v.a) | (a & t) | (b & v.b);
    b = (z & v.b) | (b & t) | (a & v.a);
    a = x;
  }
};
using Mat = array<Vec, 17>;
int rank3(Mat a) {
  Vec piv[17] = {};
  int n = 0;
  for (auto v : a)
    while (v.a | v.b) {
      int i = __builtin_ctz(v.a | v.b);
      if (v.b >> i & 1)
        swap(v.a, v.b);
      if (!(piv[i].a | piv[i].b)) {
        piv[i] = {v.b, v.a};
        n++;
        break;
      }
      v.plus(piv[i]);
    }
  return n;
}
struct Move {
  int m, c, j, i, e;
  Vec v;
};
using Frame = array<Mat, 8>;
vector<Move> moves;
long long trials;
vector<Move> witness;
int wt(int x) { return __builtin_popcount(x); }
bool feasible(const Frame &f, array<int, 8> r, int cap, int selectors) {
  int d = 0, pivot = -1, high = 0;
  for (int h = 0; h < 8; h++) {
    d += r[h];
    if (r[h] > high) {
      pivot = h;
      high = r[h];
    }
  }
  if (!d)
    return true;
  int remaining = cap - d;
  if (remaining < high)
    return false;
  int must = 1 << pivot;
  for (int h = 0; h < 8; h++)
    if (r[h] == remaining)
      must |= 1 << h;
  for (Move t : moves) {
    if ((t.m & must) != must)
      continue;
    ++trials;
    int allowed = t.m;
    array<int, 8> after = r;
    Frame g = f;
    for (int h = 0; h < 8; h++)
      if (t.m >> h & 1) {
        g[h][t.j].plus(t.v);
        after[h] = 17 - rank3(g[h]);
        if (after[h] > remaining - 1 || after[h] - r[h] + 1 > remaining - 1)
          allowed ^= 1 << h;
      }
    if ((allowed & must) != must)
      continue;
    for (int m = allowed; m; m = (m - 1) & allowed) {
      if ((m & must) != must || (!selectors && t.m != m))
        continue;
      int fee = 1 + wt(m);
      if (fee > cap)
        continue;
      auto q = after;
      Frame next = g;
      for (int h = 0; h < 8; h++)
        if (!(m >> h & 1)) {
          q[h] = r[h];
          next[h] = f[h];
        }
      if (feasible(next, q, cap - fee, selectors - (t.m != m))) {
        t.c = t.m;
        t.m = m;
        witness.push_back(t);
        return true;
      }
    }
  }
  return false;
}
int main() {
  int top, low;
  while (cin >> top >> low) {
    array<int, 8> r;
    Frame f{};
    int d = 0;
    for (int h = 0; h < 8; h++) {
      for (auto &c : f[h])
        cin >> c.a >> c.b;
      r[h] = 17 - rank3(f[h]);
      d += r[h];
    }
    assert(low == d + *max_element(r.begin(), r.end()));
    int n;
    cin >> n;
    moves.clear();
    while (n--) {
      Move t{};
      cin >> t.j >> t.i >> t.m >> t.v.a;
      t.e = 1;
      moves.push_back(t);
      swap(t.v.a, t.v.b);
      t.e = -1;
      moves.push_back(t);
    }
    stable_sort(moves.begin(), moves.end(),
                [](auto x, auto y) { return wt(x.m) > wt(y.m); });
    int bound = top;
    for (int sel = 1; sel <= top - d - 1 && bound > low; sel++) {
      for (int b = low; b < bound; b++) {
        trials = 0;
        witness.clear();
        bool hit = feasible(f, r, b, sel);
        cout << sel << " " << b << " " << trials << " " << witness.size();
        for (auto t : witness)
          cout << " " << t.j << " " << t.i << " " << t.m << " " << t.e << " "
               << t.c;
        cout << "\n";
        if (hit) {
          bound = b;
          break;
        }
      }
    }
  }
  return 0;
}
