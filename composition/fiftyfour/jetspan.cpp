// First binary collision for each of the five attaining panels.
// Label zero is pinned by F(0). For i>0 choose difference -1,0,+1.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <functional>
#include <iostream>
#include <string>
#include <vector>

using namespace std;
using Z = __int128_t;
Z mag(Z x) { return x < 0 ? -x : x; }
string dec(Z x) { return (x >= 10 ? dec(x / 10) : "") + char('0' + x % 10); }
struct Key {
  int even = 0, odd = 0;
  int64_t j = 0, k = 0;
  Z h = 0;
  auto operator<=>(const Key &) const = default;
  Key operator+(const Key &x) const {
    return {even + x.even, odd + x.odd, j + x.j, k + x.k, h + x.h};
  }
  Key operator-(const Key &x) const {
    return {even - x.even, odd - x.odd, j - x.j, k - x.k, h - x.h};
  }
};
using Masks = pair<Z, Z>;
struct Instance {
  static constexpr int limit = 95, cut = 8;
  array<Key, limit> step, sum;
  vector<pair<Key, Masks>> low;
  int r, s, t;
  // a*k + b*h, or a*j + b*k. A requested signed count fixes how
  // many increments above "all minus" to distribute on each parity.
  struct Form {
    bool first;
    Z a, b;
    array<vector<Z>, 2> cap;
    Z at(const Key &v) const {
      return first ? a * v.j + b * v.k : a * v.k + b * v.h;
    }
    void build(int i, const array<Key, limit> &steps) {
      for (int c = 0; c < 2; ++c) {
        vector<Z> L;
        Z total = 0;
        for (int j = 1; j <= i; ++j)
          if (j % 2 == c) {
            Z v = at(steps[j]);
            L.push_back(v);
            L.push_back(v);
            total -= v;
          }
        sort(L.begin(), L.end(), greater<Z>());
        cap[c].push_back(total);
        for (Z a : L)
          cap[c].push_back(cap[c].back() + a);
      }
    }
    bool pass(int n, int m, const Key &w) const {
      Z v = at(w);
      return v <= cap[0][n + w.even] + cap[1][m + w.odd] &&
             -v <= cap[0][n - w.even] + cap[1][m - w.odd];
    }
  };
  array<vector<Form>, limit> forms;

  int64_t visits = 0;
  Instance(int a, int b, int c = 0) : r(a), s(b), t(c) {
    Z p[limit][limit]{};
    for (int i = 0; i < limit; ++i) {
      p[i][0] = 1;
      for (int j = 1; j <= i; ++j)
        p[i][j] = p[i - 1][j] + p[i - 1][j - 1];
      if (i) {
        step[i] = {1 - i % 2, i % 2, a ? (int64_t)p[i][a] : 0,
                   b ? (int64_t)p[i][b] : 0, c ? p[i][c] : 0};
        sum[i] = sum[i - 1] + step[i];
        assert(sum[i].k < (Z(1) << 44) && sum[i].h < (Z(1) << 80));
        if (i > cut) {
          auto add = [&](bool first, Z a, Z b) {
            forms[i].push_back({first, a, b, {}});
            forms[i].back().build(i, step);
          };
          for (int offset : {1, 0, 2, 4, 7}) {
            const auto &v = step[i - offset];
            if (v.h)
              add(false, v.h, -v.k);
            if (v.k && offset != 0)
              add(true, v.k, -v.j);
          }
          if (step[i].j)
            add(true, 1, 0);
          if (step[i].k)
            add(true, 0, 1);
          if (step[i].h)
            add(false, 0, 1);
        }
      }
    }
  }
  bool go(int i, Key want, Masks &out) {
    ++visits;
    const auto &L = sum[i];
    if (mag(want.odd) > L.odd || mag(want.even) > L.even || mag(want.j) > L.j ||
        mag(want.k) > L.k || mag(want.h) > L.h)
      return false;
    if (i > cut)
      for (const auto &f : forms[i])
        if (!f.pass(L.even, L.odd, want))
          return false;
    if (i == cut && !low.empty()) {
      auto it = lower_bound(low.begin(), low.end(), make_pair(want, Masks{}));
      if (it == low.end() || it->first != want)
        return false;
      out = it->second;
      return true;
    }
    if (!i) {
      out = {0, 0};
      return true;
    }
    if (go(i - 1, want, out))
      return true;
    if (go(i - 1, want + step[i], out)) {
      out.second |= Z(1) << i;
      return true;
    }
    if (go(i - 1, want - step[i], out)) {
      out.first |= Z(1) << i;
      return true;
    }
    return false;
  }
  void install(int i, Key now, Z x, Z y) {
    if (i == 0) {
      low.push_back({now, {x, y}});
      return;
    }
    install(i - 1, now, x, y);
    install(i - 1, now + step[i], x | (Z(1) << i), y);
    install(i - 1, now - step[i], x, y | (Z(1) << i));
  }
  int run() {
    Masks m;
    for (int i = 1; i < limit; ++i) {
      if (i == cut + 1) {
        install(cut, {}, 0, 0);
        sort(low.begin(), low.end());
      }
      if (go(i - 1, Key{} - step[i], m)) {
        m.first |= Z(1) << i;
        cout << r << " " << s << " " << t << " " << i << " " << dec(m.first)
             << " " << dec(m.second) << " " << dec(visits) << endl;
        return i;
      }
    }
    return -1;
  }
};

int main() {
  for (const auto &q : vector<array<int, 3>>{
           {0, 0, 0}, {3, 0, 0}, {3, 8, 0}, {3, 9, 0}, {3, 9, 26}}) {
    int found = Instance(q[0], q[1], q[2]).run();
    if (found < 0)
      return 1;
  }
}
