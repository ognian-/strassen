// Distinct dated readings. Exchange prices are exact relative-order changes.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <map>
#include <numeric>
#include <set>
#include <utility>
#include <vector>
using namespace std;
using W = unsigned;
int count1(W x) { return __builtin_popcount(x); }
int bit(W x) { return __builtin_ctz(x); }

static int m, positive[32], negative[32], wanted;
static long long calls;
static vector<int> path, witness[3];
static int best[3];
static void tour(W unvisited, W known, W last, W first, int paid, bool closed) {
  ++calls;
  int r = closed ? 2 : 1;
  if (paid >= best[r])
    return;
  if (!unvisited) {
    if (closed)
      paid += count1(last ^ first);
    if (paid < best[r]) {
      best[r] = paid;
      witness[r] = path;
    }
    return;
  }
  // For each pair, the remaining requirements are + only, - only,
  // both, or neither. Both require a change. With return, two distinct
  // requirements cost two changes when the endpoints are equal.
  W a = 0, b = 0;
  for (W s = unvisited; s; s &= s - 1) {
    a |= positive[bit(s)];
    b |= negative[bit(s)];
  }
  W both = a & b;
  int lower = count1(both) + count1(known & (a ^ b) & (last ^ a));
  if (closed)
    lower += count1(both & ~(last ^ first)) +
             count1(known & (a ^ b) & (first ^ a)) +
             count1((first ^ last) & ~(a | b));
  if (paid + lower >= best[r])
    return;
  for (W s = unvisited; s; s &= s - 1) {
    int t = bit(s);
    W p = positive[t], q = p | negative[t];
    path.push_back(t);
    tour(unvisited ^ (1u << t), known | q, (last & ~q) | p,
         first | (p & ~known), paid + count1((p ^ last) & known & q), closed);
    path.pop_back();
    if (closed && path.empty())
      break; // cyclic order, first query prescribed
    if (paid + lower >= best[r])
      break;
  }
}

int main() {
  int k;
  while (scanf("%d%d%d", &m, &wanted, &k) == 3) {
    assert(m > 1 && m <= 5 && k > 0);
    vector<W> clauses(k);
    W allowed = 0;
    for (W &v : clauses) {
      assert(scanf("%u", &v) == 1 && v && !(v & 1));
      allowed |= v;
    }
    assert(count1(allowed) <= 23);
    for (int i = 1; i < (1 << m) - 1; ++i) {
      positive[i] = negative[i] = 0;
      int p = 1;
      for (int j = 0; j < m; ++j)
        for (int h = 0; h < j; ++h, p <<= 1)
          if (((i >> j) ^ (i >> h)) & 1)
            ((i >> j) & 1 ? positive[i] : negative[i]) |= p;
    }
    map<int, int> histogram;
    set<W> all;
    for (W w = allowed; w; w = (w - 1) & allowed) {
      W tight = 0;
      bool ok = true;
      for (W h : clauses) {
        int c = count1(h & w);
        if (c < wanted) {
          ok = false;
          break;
        }
        if (c == wanted)
          tight |= (w & h);
      }
      if (ok && tight == w) {
        all.insert(w);
        ++histogram[count1(w)];
      }
    }
    vector<int> g(m);
    iota(g.begin(), g.end(), 0);
    vector<vector<int>> maps;
    do {
      vector<int> h(1 << m, 0);
      for (int i = 1; i < (1 << m); ++i)
        h[i] = h[i & (i - 1)] | (1 << g[bit(i)]);
      maps.push_back(h);
    } while (next_permutation(g.begin(), g.end()));
    map<int, int> orbits;
    vector<pair<int, W>> U;
    while (!all.empty()) {
      W p = *all.begin();
      U.emplace_back(count1(p), p);
      ++orbits[count1(p)];
      set<W> R;
      for (auto &row : maps) {
        W x = 0;
        for (W b = p; b; b &= b - 1)
          x |= 1u << row[bit(b)];
        R.insert(x);
      }
      for (W x : R)
        assert(all.erase(x) == 1);
    }
    sort(U.begin(), U.end());
    calls = 0;
    for (int i = 0; i < 3; ++i) {
      witness[i].clear();
      best[i] = 100000;
    }
    for (auto &item : U) {
      int n = item.first;
      W x = item.second;
      if (n < best[0]) {
        best[0] = n;
        for (W a = x; a; a &= a - 1)
          witness[0].push_back(bit(a));
      }
      for (int i = 1; i <= 2; ++i)
        tour(x, 0, 0, 0, n, i == 2);
    }
    printf("census %lld", calls);
    for (auto &v : histogram)
      printf(" %d %d %d", v.first, v.second, orbits[v.first]);
    puts("");
    for (int i = 0; i < 3; ++i) {
      printf("answer %d", witness[i].empty() ? -1 : best[i]);
      for (int t : witness[i])
        printf(" %d", t);
      puts("");
    }
  }
}
