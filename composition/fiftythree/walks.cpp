// On-demand charged replay. One concrete, fixed naming for each tree.
// No global verdict, distance or remaining-volume information at a choice.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <tuple>
#include <unordered_map>
#include <vector>
using namespace std;
using K = uint64_t;
constexpr K endbit = K(1) << 48;
K bit(int i) { return i >= 19 ? K(1) << (i - 19) : 0; }
struct Mark {
  K m;
  int h, q;
};
struct Record {
  K arcs, yes, tried;
  int epoch;
};
struct Option {
  int i;
  Mark v;
  bool operator<(const Option &b) const {
    return tuple(v.h, -v.q, i) < tuple(b.v.h, -b.v.q, b.i);
  }
};
int fee(int h) { return max(0, h - 14) + max(0, h - 15); }
struct Program {
  int a[67]{}, b[67]{};
  K uses[67]{}, inputs[67]{};
  unordered_map<K, Record> memory;
  Mark root;
  int epoch = 0;
  void prepare(const vector<int> &out) {
    memory.clear();
    fill_n(uses, 67, 0);
    for (int i = 19; i <= 66; i++) {
      uses[a[i]] |= bit(i);
      uses[b[i]] |= bit(i);
      inputs[i] = bit(a[i]) | bit(b[i]);
      assert(a[i] != b[i] && 0 < a[i] && (a[i] < i || a[i] == 64) && 0 < b[i] &&
             (b[i] < i || b[i] == 64));
    }
    for (int x : out)
      uses[x] |= endbit;
    int t = 0, f = 0;
    for (int j = 1; j <= 18; j++) {
      t += uses[j] != 0;
      f += popcount(uses[j]) == 1;
    }
    assert(t == 15);
    root = {endbit - 1, t, f};
  }
  Record &record(Mark x) {
    auto [pos, newkey] = memory.try_emplace(x.m);
    auto &r = pos->second;
    if (newkey) {
      r.arcs = 0;
      for (K z = x.m; z; z &= z - 1) {
        int i = 19 + countr_zero(z);
        if (inputs[i] & x.m)
          continue;
        K other = (x.m ^ bit(i)) | endbit;
        if (x.h < 17 || !(uses[a[i]] & other) || !(uses[b[i]] & other))
          r.arcs |= bit(i);
      }
    }
    if (newkey || r.epoch != epoch) {
      r.epoch = epoch;
      r.yes = r.tried = 0;
    }
    return r;
  }
  Mark next(Mark x, int i) {
    x.m ^= bit(i);
    ++x.h;
    x.q += popcount(uses[i]) == 1;
    for (int j : {a[i], b[i]}) {
      int k = popcount(uses[j] & (x.m | endbit));
      x.h -= k == 0;
      x.q += (k == 1) - (k == 0);
    }
    assert(x.h <= 17);
    return x;
  }
  int check(const array<int, 48> &path) const {
    K m = endbit - 1;
    int sum = 0;
    for (int i : path) {
      assert(m & bit(i));
      assert(!(m & inputs[i]));
      int h = 0;
      for (int j = 1; j <= 66; j++)
        h += !(bit(j) & m) && bool(uses[j] & (m | endbit));
      assert(h <= 17);
      sum += fee(h);
      m ^= bit(i);
    }
    assert(!m);
    return sum;
  }
};
struct Scan {
  Program &g;
  int work = 0, touched = 0, paid = 0;
  bool paired = false, seen = false;
  array<int, 48> path{};
  int length = 0;
  bool test(Mark x, int d, int step = 0) {
    auto &r = g.record(x);
    K key = K(1) << d;
    if (r.tried & key) {
      assert(!step);
      return (r.yes & key) != 0;
    }
    r.tried |= key;
    ++touched;
    if (!x.m || !d) {
      r.yes |= key;
      return true;
    }
    K e = r.arcs;
    if (step) {
      paid += popcount(e);
      work += popcount(e);
      if (step == 4) {
        seen = true;
        for (K z = e; z; z &= z - 1) {
          int i = 19 + countr_zero(z);
          if (i >= 50) {
            assert(min(g.a[i], g.b[i]) == 37 && max(g.a[i], g.b[i]) == 41);
            paired = true;
          }
        }
      } else {
        int gate = step == 1 ? 31 : step == 2 ? 37 : 41;
        assert(e & bit(gate));
        e ^= bit(gate);
        if (test(g.next(x, gate), d - 1, step + 1)) {
          r.yes |= key;
          return true;
        }
      }
    }
    for (; e; e &= e - 1) {
      int i = 19 + countr_zero(e);
      if (!step)
        ++work;
      if (test(g.next(x, i), d - 1)) {
        r.yes |= key;
        return true;
      }
    }
    return false;
  }
  int run(int depth, bool active) {
    ++g.epoch;
    Mark x = g.root;
    int bill = 0;
    while (x.m) {
      K e = g.record(x).arcs;
      work += popcount(e);
      int gate = -1;
      if (!length && active) {
        test(g.next(x, 24), 6, 1);
        assert(seen);
        gate = paired ? 19 : 39;
        assert(e & bit(gate));
        if (!test(g.next(x, gate), 6))
          return -1;
      } else {
        Option L[48];
        int n = 0;
        for (K z = e; z; z &= z - 1) {
          int i = 19 + countr_zero(z);
          L[n++] = {i, g.next(x, i)};
        }
        sort(L, L + n);
        for (int i = 0; i < n; i++)
          if (test(L[i].v, depth)) {
            gate = L[i].i;
            break;
          }
        if (gate < 0)
          return -1;
      }
      bill += fee(x.h);
      path[length++] = gate;
      x = g.next(x, gate);
    }
    assert(length == 48 && bill == g.check(path));
    return bill;
  }
};
struct Op {
  int j, a, b;
};
using Assign = vector<Op>;
Assign read() {
  int n;
  cin >> n;
  Assign q(n);
  for (auto &x : q)
    cin >> x.j >> x.a >> x.b;
  return q;
}
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int l;
  cin >> l;
  vector<int> out(l);
  for (int &y : out)
    cin >> y;
  Program g;
  g.memory.reserve(8000);
  auto post = [&](const Assign &v) {
    for (auto x : v) {
      g.a[x.j] = x.a;
      g.b[x.j] = x.b;
    }
  };
  post(read());
  vector<Assign> axis[5];
  for (auto &R : axis) {
    int n;
    cin >> n;
    while (n--)
      R.push_back(read());
  }
  int j;
  while (cin >> j) {
    int m = j;
    for (int k = 4; k >= 0; k--) {
      int f = int(axis[k].size());
      post(axis[k][m % f]);
      m /= f;
    }
    assert(m == 0);
    g.prepare(out);
    cout << j;
    for (bool active : {true, false}) {
      // A complete walk remains identical under all further increases.
      // Always bill the registered depth and the control at twelve.
      int start = active ? 8 : 12;
      int threshold = -1;
      int cost = -1;
      int w0 = 0, w1 = 0, flag = 0;
      array<int, 48> success{};
      for (int d = start; d <= 47;) {
        Scan walk{g};
        int v = walk.run(d, active);
        if (d == start) {
          w0 = walk.work;
          flag = walk.paired;
        }
        if (d == 12)
          w1 = walk.work;
        if (v >= 0) {
          if (threshold == -1) {
            threshold = d;
            cost = v;
            success = walk.path;
          } else
            assert(cost == v && success == walk.path);
          if (d >= 12)
            break;
          d = 12;
        } else
          ++d;
      }
      assert(threshold > 0);
      Scan earlier{g};
      int v = earlier.run(start - 1, active);
      if (v >= 0)
        assert(v == cost && earlier.path == success);
      cout << ' ' << threshold << ' ' << cost << ' ' << w0 << ' ' << w1 << ' '
           << flag << ' ' << success[0] << ' ' << (v >= 0) << ' '
           << earlier.work;
    }
    cout << '\n';
  }
}
