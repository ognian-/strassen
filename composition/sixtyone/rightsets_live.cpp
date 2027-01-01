#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
int Z[15] = {32, 48, 32, 219, 34, 2, 8, 128, 1, 6, 73, 1, 8, 201, 193};
using word = vector<int>;
map<pair<word, int>, int> dp;
int best(word const &W, int r) {
  if (W.empty())
    return r ? 1000 : 0;
  if (dp.count({W, r}))
    return dp.at({W, r});
  int a = Z[W[0]], v = 1000;
  word tail(W.begin() + 1, W.end());
  for (int d = int(W.size() > 1); d < (W.size() > 1 ? 256 : 1); ++d) {
    int rem = best(tail, d);
    for (int f = (d ? 1 : 0); f <= (d ? 3 : 0); ++f) {
      unsigned x = r ^ ((f & 1) ? d : 0), y = a ^ ((f & 2) ? d : 0);
      if (f != 3)
        v = min(v, rem + popcount(x) + popcount(y));
      v = min(v, rem + 1 + popcount(x | y));
    }
  }
  return dp[{W, r}] = v;
}
void rec(word const &W, int r, int goal, word trace) {
  if (W.empty()) {
    assert(!goal && !r);
    cout << "  ";
    for (int e : trace)
      cout << e << " ";
    cout << endl;
    return;
  }
  int a = Z[W[0]];
  word tail(W.begin() + 1, W.end());
  for (int d = int(W.size() > 1); d < (W.size() > 1 ? 256 : 1); ++d) {
    int rem = best(tail, d);
    for (int f = (d ? 1 : 0); f <= (d ? 3 : 0); ++f) {
      unsigned x = r ^ ((f & 1) ? d : 0), y = a ^ ((f & 2) ? d : 0);
      for (int s = 0; s < 2; ++s) {
        if (!s && f == 3)
          continue;
        if (goal ==
            rem + (s ? 1 + popcount(x | y) : popcount(x) + popcount(y))) {
          word T = trace;
          int p = s ? (x & y) : 0;
          for (int i : {W[0], int(x) ^ p, int(y) ^ p, p, f, d, s})
            T.push_back(i);
          rec(tail, d, rem, T);
        }
      }
    }
  }
}
int main() {
  for (int k : {130, 134, 138, 142, 194, 198, 202, 206}) {
    word W;
    for (int j : {3, 6, 7, 10})
      if (k & (j == 3 ? 2 : j == 6 ? 4 : j == 7 ? 8 : 64))
        W.push_back(j);
    int target = 8 + ((k & 64) ? 2 : 0) + bool(k & 4) + bool(k & 8);
    do {
      word T = {14};
      T.insert(T.end(), W.begin(), W.end());
      int m = best(T, Z[13]);
      assert(m >= target);
      cout << k << " " << m << " " << target << " ";
      for (int x : T)
        cout << x << " ";
      cout << endl;
      if (m == target)
        rec(T, Z[13], m, {});
    } while (next_permutation(W.begin(), W.end()));
  }
}
