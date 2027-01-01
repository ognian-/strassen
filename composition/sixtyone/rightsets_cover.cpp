#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <vector>

using namespace std;
using mask = unsigned long long;
struct Pair {
  int a, b, k;
};
int T[144], P[144], state[65536], start, target;
mask cover[144];
vector<Pair> edges[59];
vector<Pair> chosen;
vector<int> stock;
long long visits = 0;
bool clean(int S) {
  if (popcount(unsigned(S)) <= 1)
    return true;
  for (int i : stock) {
    int x = S & T[i];
    if (popcount(unsigned(x)) * 2 == popcount(unsigned(S)) && clean(x) &&
        clean(S ^ x))
      return true;
  }
  return false;
}
bool visit(mask need, int extra) {
  ++visits;
  if (stock.size() + extra > size_t(target))
    return false;
  if (stock.size() == size_t(target))
    return !need && clean(T[start]) && clean(65535 ^ T[start]);
  int q = 58;
  for (mask w = need; w; w &= w - 1) {
    int t = countr_zero(w);
    if (edges[t].size() < edges[q].size())
      q = t;
  }
  for (auto [i, j, k] : edges[q]) {
    if (state[P[k]] || state[P[i]] < 0 || state[P[j]] < 0)
      continue;
    int a = i, b = j;
    if (state[P[a]])
      swap(a, b);
    if (state[P[a]] || (state[P[b]] && (!extra || state[P[b]] != 1 + b)))
      continue;
    bool join = state[P[b]];
    if (!join && stock.size() + 2 > size_t(target))
      continue;
    state[P[a]] = 1 + a;
    state[P[b]] = 1 + b;
    state[P[k]] = -1;
    stock.push_back(a);
    if (!join)
      stock.push_back(b);
    chosen.push_back({i, j, k});
    if (visit(need & ~(cover[i] | cover[j]), extra - int(join)))
      return true;
    if (!join)
      stock.pop_back();
    stock.pop_back();
    chosen.pop_back();
    state[P[a]] = state[P[k]] = 0;
    if (!join)
      state[P[b]] = 0;
  }
  return false;
}
void solve(int first, vector<Pair> const &catalog) {
  start = first;
  for (int j = 0; j < 144; ++j) {
    cover[j] = 0;
    int c = 0;
    for (int H : {T[start], 65535 ^ T[start]}) {
      for (int a = 0; a < 16; ++a)
        if ((H >> a) & 1)
          for (int b = 0; b < a; ++b)
            if ((H >> b) & 1)
              cover[j] |= mask(((T[j] >> a) ^ (T[j] >> b)) & 1) << (c++);
      cover[j] |= mask(popcount(unsigned(H & T[j])) == 4) << (c++);
    }
    assert(c == 58);
  }
  for (auto &v : edges)
    v.clear();
  for (auto e : catalog) {
    for (int t = 0; t <= 58; ++t)
      if (t == 58 || (((cover[e.a] | cover[e.b]) >> t) & 1))
        edges[t].push_back(e);
  }
  fill(begin(state), end(state), 0);
  state[P[start]] = -1;
  stock.clear();
  chosen.clear();
  for (int mode = 0; mode < 2; ++mode) {
    bool done = false;
    for (int bill = 5; bill <= 14 && !done; ++bill) {
      for (target = 3; target <= 9; ++target) {
        int backs = bill - target;
        if (backs < (target + 1) / 2 || backs >= target ||
            (!mode && backs != (target + 1) / 2))
          continue;
        visits = 0;
        bool ok = visit((1ULL << 58) - 1, 2 * backs - target);
        cout << start << " " << mode << " " << target << " " << backs << " "
             << visits;
        if (ok)
          for (auto [a, b, k] : chosen)
            cout << " " << a << " " << b << " " << k;
        cout << endl;
        if (ok) {
          done = true;
          break;
        }
      }
    }
    assert(done);
    fill(begin(state), end(state), 0);
    state[P[start]] = -1;
    stock.clear();
    chosen.clear();
  }
}
int main() {
  vector<Pair> catalog;
  int at[65536] = {};
  for (int i = 0; i < 144; ++i) {
    cin >> T[i] >> P[i];
    assert(!at[T[i]]);
    at[T[i]] = at[65535 ^ T[i]] = i + 1;
  }
  for (int i = 0; i < 144; ++i)
    for (int j = 0; j < i; ++j) {
      int k = at[T[i] ^ T[j]] - 1;
      if (k >= 0 && P[i] != P[j] && P[j] != P[k] && P[i] != P[k])
        catalog.push_back({i, j, k});
    }
  for (int i : {78, 79})
    solve(i, catalog);
}
