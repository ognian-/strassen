// Paid early charts and late rows with one global fault.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
using namespace std;
using m = uint64_t;
constexpr int INF = 10000;
constexpr m ALL = (1ull << 44) - 1;
struct State {
  m s, c;
  bool operator==(const State &) const = default;
};
struct Hash {
  size_t operator()(const State &v) const {
    return v.s * 0x9e3779b97f4a7c15ull ^ v.c * 0xbf58476d1ce4e5b9ull;
  }
};
struct Fee {
  int bill = INF, op = -1;
};
struct Slot {
  unordered_map<m, Fee> normal, erased;
  unordered_map<State, Fee, Hash> wrong;
  unordered_map<State, int, Hash> failed;
  unordered_map<m, bool> possible;
};
constexpr int early = 4;
struct Solver {
  Slot slots[5];
  int both, full;
  m test[11], goals[9]{}, first[9]{};
  int a[44], b[44];
  m row[32]{};
  int price(m s) const {
    int fee = 1 + popcount(s);
    for (int j = 0; j < 6; j++)
      if (s & test[j])
        fee += 3;
    return fee;
  }
  void read() {
    cin >> both >> full;
    for (auto &v : test)
      cin >> v;
    for (auto &v : a)
      cin >> v;
    for (auto &v : b)
      cin >> v;
    for (int i = 0; i < 44; i++) {
      int t = 0;
      for (int j = 0; j < 5; j++)
        t |= ((test[j + 6] >> i) & 1) << j;
      row[t] |= 1ull << i;
      for (int j = 0; j < 9; j++) {
        if (a[i] >> j & 1)
          first[j] |= 1ull << i;
        if (b[i] >> j & 1)
          goals[j] |= 1ull << i;
      }
    }
  }
  int choices(m s) const {
    if (!both || full) {
      for (auto t : first)
        if (!(s & ~t))
          return 8;
      return 0;
    }
    int z = 0;
    for (int i = 0; i < 3; i++)
      if (!(s & ~first[i]))
        z |= 1 << i;
    return z;
  }
  bool done(m s, int p) const {
    for (int i = 0; i < 9; i++)
      if ((p == 3 || i / 3 == p) && !(s & ~goals[i]))
        return true;
    return false;
  }
  bool possible(m s, int p) {
    auto &T = slots[p].possible;
    auto it = T.find(s);
    if (it != T.end())
      return it->second;
    for (m t : row)
      if (t & s && !done(t & s, p))
        return T.emplace(s, false).first->second;
    return T.emplace(s, true).first->second;
  }
  Fee ordinary(m s, int p, bool erase) {
    if (p != early && done(s, p))
      return {0, 0};
    auto &T = erase ? slots[p].erased : slots[p].normal;
    auto it = T.find(s);
    if (it != T.end())
      return it->second;
    Fee best;
    if (p != early && !possible(s, p))
      return T.emplace(s, best).first->second;
    if (p == early) {
      for (unsigned x = choices(s); x; x &= x - 1) {
        int q = countr_zero(x);
        int price = ordinary(s, q, erase).bill;
        if (price < best.bill)
          best = {price, q + 12};
      }
    }
    int bare = erase ? ordinary(s, p, false).bill : 0;
    for (int i = p == early ? 0 : 6; i < (p == early ? 6 : 11); i++) {
      m left = s & test[i], right = s ^ left;
      if (!left || !right)
        continue;
      int c = min(price(left), price(right));
      if (c + bare >= best.bill)
        continue;
      int a = ordinary(left, p, erase).bill;
      if (c + a >= best.bill)
        continue;
      int b = ordinary(right, p, erase).bill;
      int bill = c + max({a, b, bare});
      if (bill < best.bill)
        best = {bill, i + 1};
    }
    return T.emplace(s, best).first->second;
  }
  Fee wrong(m s, m c, int p, int cap = INF - 1) {
    if (!c)
      return ordinary(s, p, false);
    if (p != early && done(s, p))
      return {0, 0};
    auto &t = slots[p];
    State key{s, c};
    auto it = t.wrong.find(key);
    if (it != t.wrong.end())
      return it->second;
    auto fail = t.failed.find(key);
    if (fail != t.failed.end() && fail->second >= cap)
      return {};
    if (ordinary(s, p, false).bill > cap)
      return {};
    Fee best;
    if (p == early) {
      for (unsigned x = choices(s); x; x &= x - 1) {
        int q = countr_zero(x);
        int fee = wrong(s, c, q, min(cap, best.bill - 1)).bill;
        if (fee <= cap && fee < best.bill)
          best = {fee, q + 12};
      }
    }
    array<pair<int, int>, 6> order;
    int n = 0;
    for (int i = p == early ? 0 : 6; i < (p == early ? 6 : 11); i++) {
      m a = s & test[i], b = s ^ a;
      if (!a || !b)
        continue;
      int z = min(price(a), price(b));
      int bound = z + max(ordinary(a | c, p, false).bill,
                          ordinary(b | c, p, false).bill);
      if (bound <= cap && bound < best.bill)
        order[n++] = {bound, i};
    }
    sort(order.begin(), order.begin() + n);
    for (int j = 0; j < n; j++) {
      auto [lb, i] = order[j];
      if (lb >= best.bill)
        break;
      m a = s & test[i], b = s ^ a;
      if (popcount(a & c) < popcount(b & c))
        swap(a, b);
      int z = min(price(a), price(b));
      int limit = min(cap, best.bill - 1) - z;
      int x = wrong(c | a, c & a, p, limit).bill;
      if (x > limit)
        continue;
      int y = wrong(c | b, c & b, p, limit).bill;
      if (y > limit)
        continue;
      best = {z + max(x, y), i + 1};
    }
    if (best.bill < INF)
      t.wrong.emplace(key, best);
    else
      t.failed[key] = cap;
    return best;
  }
  void trace(m s, m c, int p, int mode, string &word) {
    auto z = mode == 2 ? wrong(s, c, p) : ordinary(s, p, mode == 1);
    assert(z.op >= 0);
    word.push_back("0123456789abcdef"[z.op]);
    if (!z.op)
      return;
    if (z.op >= 12) {
      trace(s, c, z.op - 12, mode, word);
      return;
    }
    m a = s & test[z.op - 1], b = s ^ a;
    if (mode == 2) {
      trace(a | c, a & c, p, mode, word);
      trace(b | c, b & c, p, mode, word);
    } else {
      trace(a, 0, p, mode, word);
      trace(b, 0, p, mode, word);
      if (mode == 1)
        trace(s, 0, p, 0, word);
    }
  }
  void solve() {
    for (int mode = 0; mode < 3; mode++) {
      auto z =
          mode == 2 ? wrong(ALL, ALL, early) : ordinary(ALL, early, mode == 1);
      string word;
      trace(ALL, ALL, early, mode, word);
      cout << z.bill << " " << word << " ";
    }
    int h = 0, e = 0, w = 0;
    for (auto &t : slots) {
      h += t.normal.size();
      e += t.erased.size();
      w += t.wrong.size();
    }
    cout << h << " " << e << " " << w << "\n" << flush;
  }
};
int main() {
  int n;
  cin >> n;
  for (int i = 0; i < n; i++) {
    Solver s;
    s.read();
    s.solve();
  }
}
