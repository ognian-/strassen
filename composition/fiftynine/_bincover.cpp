// An exact hitting-set count on the installed and family-restricted bins.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

using namespace std;
using U = uint64_t;
struct Set {
  array<U, 6> x = {};
  bool has(int i) const { return (x[i / 64] >> (i % 64)) & 1; }
  void include(int i) { x[i / 64] |= U(1) << (i % 64); }
  int count() const {
    int n = 0;
    for (auto a : x)
      n += popcount(a);
    return n;
  }
  bool meet(const Set &s) {
    U r = 0;
    for (int j = 0; j < 6; j++)
      r |= (x[j] &= s.x[j]);
    return r;
  }
  int first() const {
    for (int i = 0; i < 6; i++)
      if (x[i])
        return 64 * i + countr_zero(x[i]);
    return -1;
  }
};
struct Solve {
  vector<Set> wants;
  vector<vector<int>> todo;
  vector<int> current, example;
  U nodes = 0;
  bool stop = false;
  U run(int depth, Set avail) {
    auto &W = todo[depth];
    nodes++;
    assert(!W.empty());
    if (depth == 1) {
      for (int j : W)
        if (!avail.meet(wants[j]))
          return 0;
      if (example.empty()) {
        example = current;
        example.push_back(avail.first());
      }
      return avail.count();
    }
    Set x = avail;
    if (!x.meet(wants[W.front()]))
      return 0;
    auto &next = todo[depth - 1];
    U value = 0;
    for (int i = 0; i < 6; i++) {
      while (x.x[i]) {
        int b = countr_zero(x.x[i]), p = 64 * i + b;
        avail.x[i] ^= U(1) << b;
        x.x[i] &= x.x[i] - 1;
        next.clear();
        // Keep the first unanswered obligation and remove all successful
        // ones. At two slots the remaining intersection can be priced here.
        if (depth == 2) {
          Set y = avail;
          bool ok = true;
          for (int k : W)
            if (!wants[k].has(p) && !y.meet(wants[k])) {
              ok = false;
              break;
            }
          if (!ok || y.first() < 0)
            continue;
          if (example.empty()) {
            example = current;
            example.push_back(p);
            example.push_back(y.first());
          }
          value += y.count();
        } else {
          for (int j : W)
            if (!wants[j].has(p))
              next.push_back(j);
          current.push_back(p);
          value += run(depth - 1, avail);
          current.pop_back();
        }
        if (stop && value)
          return value;
      }
    }
    return value;
  }
};

int main() {
  int n, m, limit;
  while (cin >> n >> m >> limit) {
    assert(n > 0 && n <= 384 && m > 0);
    Set all;
    for (int i = 0; i < n; ++i)
      all.include(i);
    Solve s;
    for (int i = 0; i < m; i++) {
      int z;
      cin >> z;
      Set a;
      for (int j = 0; j < z; j++) {
        int k;
        cin >> k;
        assert(k >= 0 && k < n);
        a.include(k);
      }
      assert(z > 0 && a.count() == z);
      s.wants.push_back(a);
    }
    for (int size = 1;; ++size) {
      assert(size <= 14);
      s.todo.assign(size + 1, {});
      for (int j = 0; j < m; j++)
        s.todo[size].push_back(j);
      s.nodes = 0;
      s.stop = size > limit;
      U x = s.run(size, all);
      cout << size << " " << s.nodes << " " << (s.stop && x ? 1 : x);
      if (x) {
        assert(s.example.size() == size_t(size));
        for (int p : s.example)
          cout << " " << p;
      }
      cout << endl;
      if (x)
        break;
    }
  }
}
