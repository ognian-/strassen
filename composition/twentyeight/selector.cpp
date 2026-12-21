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
map<vector<int>, vector<Move>> plans;
void saveplan() {
  vector<int> key;
  for (auto t : witness)
    if (t.c != t.m)
      key.push_back(t.m);
  sort(key.begin(), key.end());
  plans.emplace(key, witness);
}
#include "install.inc"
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
    for (int b = low; b < top; b++) {
      plans.clear();
      trials = 0;
      enumerate_masks(f, r, b, d);
      for (auto &[key, w] : plans) {
        int fee = w.size();
        for (auto t : w)
          fee += wt(t.m);
        if (fee != b)
          continue;
        cout << key.size() << " " << fee << " " << trials << " " << w.size();
        for (auto t : w)
          cout << " " << t.j << " " << t.i << " " << t.m << " " << t.e << " "
               << t.c;
        cout << "\n";
      }
    }
  }
}