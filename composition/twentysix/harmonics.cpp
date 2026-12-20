// All ideals inside the union of principal lower sets of violating
// histories. Outside these sets nothing can return to a price-three ideal.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>
using namespace std;
using M = unsigned long long;
using Z = __uint128_t;
M low[64], high[64];
struct Panel {
  vector<M> masks;
  unordered_map<M, int> index;
  vector<array<int, 63>> step;
  int add(M m) {
    auto p = index.emplace(m, masks.size());
    if (p.second)
      masks.push_back(m);
    return p.first->second;
  }
  template <class T> vector<int> codes(const vector<T> &values) {
    map<T, int> used;
    vector<int> out;
    for (const auto &v : values)
      out.push_back(used.emplace(v, used.size()).first->second);
    return out;
  }
  int count(const vector<int> &x) {
    return 1 + *max_element(x.begin(), x.end());
  }
  vector<int> refine(const vector<int> &groups) {
    vector<array<int, 64>> sig(masks.size());
    for (int i = 0; i < int(masks.size()); i++) {
      sig[i][0] = groups[i];
      for (int j = 0; j < 63; j++)
        sig[i][j + 1] = groups[step[i][j]];
    }
    return codes(sig);
  }
  void measure(const vector<M> &values) {
    vector<Z> avg(values.begin(), values.end());
    // Every principal addition is idempotent. Iterate from a frozen
    // copy so no command is applied twice.
    for (int j = 0; j < 63; j++) {
      auto old = avg;
      for (int i = 0; i < int(masks.size()); i++)
        avg[i] += old[step[i][j]];
    }
    auto base = codes(values);
    int truth = count(base), depth = 0;
    while (true) {
      auto next = refine(base);
      if (count(next) == truth)
        break;
      truth = count(next);
      depth++;
      base = move(next);
    }
    auto layer = codes(avg);
    vector<int> curve;
    int first = -1;
    while (true) {
      vector<pair<M, int>> together;
      for (int i = 0; i < int(masks.size()); i++)
        together.push_back({values[i], layer[i]});
      int n = count(codes(together));
      if (first < 0 && n == truth)
        first = curve.size() / 2;
      curve.push_back(count(layer));
      curve.push_back(n);
      if (count(layer) == truth)
        break;
      auto next = refine(layer);
      assert(count(next) > count(layer) && count(next) <= truth);
      layer = move(next);
    }
    cout << " " << depth << " " << first << " " << curve.size();
    for (auto n : curve)
      cout << " " << n;
  }
  void run() {
    int n;
    cin >> n;
    add(0);
    for (int i = 1; i <= n; i++) {
      M m;
      cin >> m;
      assert(m && add(m) == i);
    }
    for (int i = 1; i < int(masks.size()); i++) {
      M m = masks[i];
      for (M x = m & ~M(1); x; x &= x - 1) {
        int j = __builtin_ctzll(x);
        if ((m & high[j]) == (M(1) << j))
          add(m ^ (M(1) << j));
      }
    }
    int count = masks.size();
    step.resize(count);
    vector<M> price(count), weight(count), first(count), all(count);
    for (int i = 1; i < count; i++) {
      M m = masks[i];
      int cost = 100;
      for (int j = 1; j < 64; j++) {
        M v = m | low[j];
        auto t = index.find(v);
        int target = t == index.end() ? 0 : t->second;
        step[i][j - 1] = target;
        if (i <= n && (!target || target > n)) {
          int fee = __builtin_popcountll(v ^ m);
          if (fee < cost) {
            all[i] = 0;
            cost = fee;
            first[i] = j;
          }
          if (fee == cost)
            all[i] |= M(1) << j;
        }
      }
      if (i <= n) {
        assert(cost > 0 && cost < 100);
        price[i] = 1;
        weight[i] = cost;
      }
    }
    cout << count;
    for (const auto &v : {price, weight, first, all})
      measure(v);
    cout << "\n";
  }
};
int main() {
  for (int i = 0; i < 64; i++)
    for (int j = 0; j < 64; j++)
      if ((i & j) == j) {
        low[i] |= M(1) << j;
        high[j] |= M(1) << i;
      }
  int n;
  cin >> n;
  while (n--) {
    Panel p;
    p.run();
  }
}
