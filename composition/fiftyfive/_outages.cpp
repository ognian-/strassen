// Two permanent physical lane losses. Maxima/minima are componentwise:
// the three independent objectives need not share one optimizing route.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <tuple>
#include <unordered_map>
#include <vector>
using namespace std;
using V = array<int, 3>;
using Key = uint64_t;
const int BAD = 100000;
const V inf = {BAD, BAD, BAD}, good = {0, 0, 0};
int wt(int x) { return popcount((unsigned)x); }
V high(V a, V b) {
  for (int i = 0; i < 3; i++)
    a[i] = max(a[i], b[i]);
  return a;
}
V low(V a, V b) {
  for (int i = 0; i < 3; i++)
    a[i] = min(a[i], b[i]);
  return a;
}
V pay(V a, int hit, int marked) {
  if (a[0] >= BAD)
    return inf;
  return {a[0] + wt(hit), a[1] + wt(hit & ~marked), max(a[2], wt(hit))};
}
struct Case {
  string w;
  int h, n, nomoves;
  vector<int> mask, A;
  unordered_map<Key, V> memo;
  map<tuple<int, V>, vector<pair<int, int>>> valid;
  vector<pair<int, int>> &places(int t, V stock) {
    auto [it, new_] = valid.try_emplace({t, stock});
    auto &out = it->second;
    if (!new_)
      return out;
    int full = mask[t];
    for (int p = 0; p <= full; p++) {
      if (wt(p & A[t]) > stock[0] || wt(p & ~A[t]) > stock[1])
        continue;
      int f = full ^ p;
      if (wt(f) <= stock[2])
        out.emplace_back(p, 0);
      if (wt(f) <= stock[2] + 1)
        for (int z = f; z; z &= z - 1)
          out.emplace_back(p, z & -z);
    }
    return out;
  }
  V future(int t, int p, int w, int m, int left, int free, V stock) {
    if (t + 1 == n)
      return good;
    int u = mask[t + 1];
    return before(t + 1, (p * 2) & u, (w * 2) & u, (m * 2) & u, left, free,
                  stock);
  }
  V fail(int t, int p, int w, int m, int left, int type, int lost, V stock) {
    V out = inf;
    stock[type]--;
    for (auto [q, z] : places(t, stock)) {
      int moved = (p ^ q) | (left == 1 ? 0 : (w ^ z)) | lost;
      V x = future(t, q, z, m | moved, left - 1, !nomoves, stock);
      out = low(out, pay(x, moved, m));
    }
    return out;
  }
  unordered_map<Key, V> replies;
  V phase(int t, int q, int z, int charged, int left, int free, V stock) {
    if (!left)
      return future(t, q, 0, charged, left, free, stock);
    Key code = ((t * 3 + left) * 2 + free);
    for (int x : stock)
      code = (code << 4) + x;
    for (int x : {q, z, charged})
      code = (code << h) + x;
    auto found = replies.find(code);
    if (found != replies.end())
      return found->second;
    auto v = future(t, q, z, charged, left, free, stock);
    if (left) {
      int occupied[3] = {q & A[t], q & ~A[t], mask[t] ^ q ^ z};
      for (int j = 0; j < 3; j++) {
        int bits = occupied[j];
        if (wt(bits) < stock[j])
          v = high(v, fail(t, q, z, charged, left, j, 0, stock));
        for (; bits; bits &= bits - 1)
          v = high(v, fail(t, q, z, charged, left, j, bits & -bits, stock));
      }
    }
    replies.emplace(code, v);
    return v;
  }
  V before(int t, int p, int w, int m, int left, int free, V stock) {
    // All old surviving assignments. The new job at bit zero has yet to enter.
    if (!left)
      w = 0;
    Key code = ((t * 3 + left) * 2 + free);
    for (int x : stock)
      code = (code << 4) + x;
    for (int x : {p, w, m})
      code = (code << h) + x;
    auto [it, new_] = memo.try_emplace(code, inf);
    V &best = it->second;
    if (!new_)
      return best;
    for (auto [q, z] : places(t, stock)) {
      int hit = ((p ^ q) | (left ? (w ^ z) : 0)) & ~1;
      if (hit && !free)
        continue;
      int charged = m | hit;
      V v = phase(t, q, z, charged, left, free, stock);
      best = low(best, pay(v, hit, m));
    }
    return best;
  }
  void run(V stock) {
    n = w.size();
    int a = 0, all = 0;
    for (char letter : w) {
      if (letter == 'a' || letter == 'b')
        a = all = 0;
      all = (2 * all + 1) & ((1 << h) - 1);
      a = (2 * a + (letter == 'A' || letter == 'a')) & all;
      mask.push_back(all);
      A.push_back(a);
    }
    for (int u : {1, 0}) {
      nomoves = u;
      for (int k : {1, 2}) {
        V v = before(0, 0, 0, 0, k, 0, stock);
        for (int x : v)
          cout << (x >= BAD ? -1 : x) << ' ';
      }
      memo.clear();
      replies.clear();
    }
    cout << '\n';
  }
};
int main() {
  ios::sync_with_stdio(false);
  string w;
  int h;
  V stock;
  while (cin >> w >> h >> stock[0] >> stock[1] >> stock[2]) {
    assert(w.size() < 256 && h <= 13 &&
           *max_element(stock.begin(), stock.end()) <= 13);
    Case c;
    c.w = w;
    c.h = h;
    c.run(stock);
  }
}
