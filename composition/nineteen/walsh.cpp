// Lower bounds for three mixed gates, projecting each boundary to a raw arm.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using V = array<int, 8>;
using M = uint64_t;
struct Rep {
  vector<M> two, three, both, doubled, two_signs;
};
struct Arm {
  vector<M> deps;
  vector<Rep> reps;
};
const M absent = ~M(0);
// Balanced base 17 is injective for coordinates between -8 and 8.
long long key(const V &v) {
  long long k = 0;
  for (int x : v)
    k = 17 * k + x;
  return k;
}
void compress(vector<M> &v) {
  sort(v.begin(), v.end());
  v.erase(unique(v.begin(), v.end()), v.end());
}
int main() {
  int n, h, p;
  cin >> n >> h >> p;
  vector<long long> names(n);
  for (auto &k : names) {
    V v;
    for (int &x : v) {
      cin >> x;
      assert(abs(x) <= 2);
    }
    k = key(v);
  }
  vector<Arm> arms(h);
  for (auto &a : arms) {
    int m;
    cin >> m;
    a.deps.assign(n, absent);
    a.reps.resize(n);
    unordered_map<long long, M> raw;
    unordered_map<long long, vector<M>> pairs;
    while (m--) {
      int j;
      M d;
      cin >> j >> d;
      a.deps[j] = d;
      raw[names[j]] = raw[-names[j]] = d;
    }
    for (auto [u, d] : raw)
      for (auto [v, e] : raw)
        pairs[u + v].push_back(d | e);
    for (int i = 0; i < n; i++) {
      long long v = names[i];
      auto &r = a.reps[i];
      r.two = pairs[v];
      r.three = r.two;
      for (auto [u, d] : raw) {
        if (raw.count(v - u) && raw.count(v + u))
          r.both.push_back(d | raw[v - u] | raw[v + u]);
        auto it = pairs.find(v - u);
        if (it != pairs.end())
          for (M e : it->second)
            r.three.push_back(d | e);
      }
      for (auto &[u, deps] : pairs)
        if (raw.count(v - u) && raw.count(v + u)) {
          for (M d : deps)
            r.two_signs.push_back(d | raw[v - u] | raw[v + u]);
        }
      compress(r.two_signs);
      compress(r.two);
      compress(r.three);
      compress(r.both);
      if (raw.count(2 * v))
        for (M d : r.two)
          r.doubled.push_back(d | raw[2 * v]);
    }
  }
  long long counts[9] = {};
  int best[9];
  fill(best, best + 9, 99);
  auto score = [&](int k, int tail, M mask) {
    counts[k]++;
    best[k] = min(best[k], tail + __builtin_popcountll(mask));
  };
  while (p--) {
    int tail, m;
    cin >> tail >> m;
    vector<int> need(m);
    for (auto &i : need)
      cin >> i;
    for (auto &a : arms) {
      int missing = 0;
      for (int i : need)
        if (a.deps[i] == absent && ++missing > 3)
          break;
      if (missing > 3)
        continue;
      auto rest = [&](int v, int w = -1, int z = -1) {
        M b = 0;
        for (int i : need)
          if (i != v && i != w && i != z)
            b |= a.deps[i];
        return b;
      };
      for (int v : need) {
        if (!a.deps[v])
          continue;
        auto &r = a.reps[v];
        if (missing == int(a.deps[v] == absent)) {
          M b = rest(v);
          score(0, tail, b);
          for (M d : r.doubled)
            score(1, tail, b | d);
        }
        if (r.three.empty())
          continue;
        for (int w : need) {
          if (w >= v || !a.deps[w])
            continue;
          auto &s = a.reps[w];
          if (s.three.empty())
            continue;
          int count = (a.deps[v] == absent) + (a.deps[w] == absent);
          if (missing == count) {
            M b = rest(v, w);
            if (tail + __builtin_popcountll(b) <= 27) {
              auto combine = [&](int k, const vector<M> &x,
                                 const vector<M> &y) {
                for (M i : x)
                  for (M j : y)
                    score(k, tail, b | i | j);
              };
              combine(2, r.three, s.three);
              combine(7, r.three, s.two);
              combine(7, s.three, r.two);
              combine(8, r.two_signs, s.three);
              combine(8, s.two_signs, r.three);
              combine(3, r.both, s.three);
              combine(3, s.both, r.three);
              combine(4, r.doubled, s.three);
              combine(4, s.doubled, r.three);
            }
          }
          if (r.two.empty() || s.two.empty())
            continue;
          for (int z : need) {
            if (z >= w || !a.deps[z] ||
                missing != count + int(a.deps[z] == absent))
              continue;
            auto &t = a.reps[z];
            if (t.two.empty())
              continue;
            M b = rest(v, w, z);
            if (tail + __builtin_popcountll(b) > 27)
              continue;
            for (M i : r.two)
              for (M j : s.two)
                for (M k : t.two)
                  score(5, tail, b | i | j | k);
            for (M i : r.both)
              for (M j : s.two)
                for (M k : t.two)
                  score(6, tail, b | i | j | k);
            for (M i : r.two)
              for (M j : s.both)
                for (M k : t.two)
                  score(6, tail, b | i | j | k);
            for (M i : r.two)
              for (M j : s.two)
                for (M k : t.both)
                  score(6, tail, b | i | j | k);
          }
        }
      }
    }
  }
  for (int k = 0; k < 9; k++)
    cout << best[k] << " " << counts[k] << "\n";
}
