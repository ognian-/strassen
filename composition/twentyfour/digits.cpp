// Bounded search modulo four. Carry genuine lifted odd pivots at the first
// layer and divide only residuals with identically zero parity.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
struct Row {
  unsigned x, y;
  void sub(const Row &r) {
    y ^= r.y ^ (~x & r.x);
    x ^= r.x;
  }
};
using Group = vector<Row>;
struct State {
  Row first[21] = {};
  unsigned second[21] = {};
  int len = 0;
  void add(Row r) {
    while (r.x) {
      int j = __builtin_ctz(r.x);
      if (!first[j].x) {
        first[j] = r;
        len++;
        r.y = r.x;
        break;
      }
      r.sub(first[j]);
    }
    while (r.y) {
      unsigned &a = second[__builtin_ctz(r.y)];
      if (!a) {
        a = r.y;
        len++;
        break;
      }
      r.y ^= a;
    }
  }
  void add(const Group &g) {
    for (Row r : g)
      add(r);
  }
  bool parity(unsigned v) const {
    while (v) {
      auto &r = first[__builtin_ctz(v)];
      if (!r.x)
        return false;
      v ^= r.x;
    }
    return true;
  }
  bool has(unsigned v) const {
    while (v) {
      unsigned a = second[__builtin_ctz(v)];
      if (!a)
        return false;
      v ^= a;
    }
    return true;
  }
};
int main() {
  int n, trials;
  unsigned f;
  cin >> n >> f >> trials;
  vector<Group> cols(n);
  for (auto &g : cols) {
    int l;
    cin >> l;
    g.resize(l);
    for (auto &r : g)
      cin >> r.x >> r.y;
  }
  while (trials--) {
    Row r;
    cin >> r.x >> r.y;
    State initial;
    initial.add(r);
    vector<int> ids;
    for (int i = 0; i < n; i++) {
      State test = initial;
      test.add(cols[i]);
      if (test.len > initial.len && !test.has(f))
        ids.push_back(i);
    }
    long long attempts[7] = {};
    int label[6] = {};
    int phase = 0;
    auto visit = [&](auto &again, int idx, int j, const State &prev) -> void {
      for (; idx + 6 - j <= (int)ids.size() && !phase; idx++) {
        int i = ids[idx];
        State cur = prev;
        cur.add(cols[i]);
        attempts[j + 1]++;
        if (attempts[6] > 5000000) {
          phase = 2;
          break;
        }
        if (prev.len == cur.len)
          continue;
        label[j] = i;
        if (j < 5) {
          if (!cur.has(f))
            again(again, idx + 1, j + 1, cur);
        } else if (cur.has(f) && !cur.parity(f)) {
          bool works = true;
          for (int drop = 0; drop < 5 && works; drop++) {
            State t = initial;
            for (int h = 0; h < 6; h++)
              if (h != drop)
                t.add(cols[label[h]]);
            if (t.has(f))
              works = false;
          }
          if (works)
            phase = 1;
        }
      }
    };
    if (!initial.has(f))
      visit(visit, 0, 0, initial);
    cout << phase << " " << ids.size();
    for (int j = 1; j <= 6; j++)
      cout << " " << attempts[j];
    if (phase == 1)
      for (int w : label)
        cout << " " << w;
    cout << "\n";
  }
}
