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
  unordered_map<long long, int> address;
  for (int j = 0; j < n; j++)
    address[abs(names[j])] = j;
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
  long long counts[17] = {};
  int best[17];
  fill(best, best + 17, 99);
  auto score = [&](int k, int tail, M mask) {
    counts[k]++;
    best[k] = min(best[k], tail + __builtin_popcountll(mask));
  };
#ifdef XX_MIXED
  vector<vector<vector<M>>> with_double(h, vector<vector<M>>(n));
  for (int j = 0; j < h; j++)
    for (int v = 0; v < n; v++) {
      auto &arm = arms[j];
      for (int u = 0; u < n; u++)
        for (int sign : {1, -1}) {
          long long diff = abs(names[v] + sign * names[u]);
          if (!diff || diff % 2 || !address.count(diff) ||
              !address.count(diff / 2))
            continue;
          M b = arm.deps[u] | arm.deps[address.at(diff)];
          if (b != absent)
            with_double[j][v].push_back(b);
        }
    }
#endif
  while (p--) {
    int tail, m;
    cin >> tail >> m;
    vector<int> need(m);
    for (auto &i : need)
      cin >> i;
#ifdef XX_MIXED
    for (int i : need)
      for (int j : need)
        assert(abs(names[i]) != 2 * abs(names[j]));
#endif
    for (auto &a : arms) {
#ifdef XXI_FOUR
#include "../twentyone/four.h"
#else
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
#ifdef XX_MIXED
          if (tail + __builtin_popcountll(b) <= 27) {
            for (M d : with_double[&a - arms.data()][v])
              score(14, tail, b | d);
            for (int j : need)
              for (int k : need)
                if (j != v && k != v && a.deps[j] != absent &&
                    a.deps[k] != absent &&
                    (abs(names[j] + names[k]) == abs(names[v]) ||
                     abs(names[j] - names[k]) == abs(names[v])))
                  score(12, tail, b);
          }
          if (tail + __builtin_popcountll(b) <= 29)
            for (M d : r.two_signs)
              score(9, tail, b | d);
#endif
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
#ifdef XX_MIXED
              // Credited root A, credited sum T, missing W=T-A.
              // The remaining raw parent must be T+A or W. In the first
              // case correcting W from that parent also needs 2A or 2T.
              auto lookup = [&](long long x) {
                if (auto it = address.find(abs(x)); it != address.end())
                  return a.deps[it->second];
                return absent;
              };
              if (tail + __builtin_popcountll(b) <= 26) {
                // All three candidates of a credited sum are missing
                // somewhere. Each has a supply using at most two terms.
                for (auto t :
                     {abs(names[v] + names[w]), abs(names[v] - names[w])}) {
                  if (!address.count(t))
                    continue;
                  int z = address.at(t);
                  if (z == v || z == w)
                    continue;
                  for (auto i : r.two)
                    for (auto j : s.two)
                      for (auto k : a.reps[z].two)
                        score(15, tail, b | i | j | k);
                  // The opposite arm also misses two names in the short
                  // suffix. At least one of its raw roots is required here.
                  auto coupled = [&](long long T, long long V, bool shortT) {
                    auto W = T - V;
                    for (int id : need)
                      for (int sign : {1, -1}) {
                        if (id == v || id == w || id == z ||
                            a.deps[id] == absent)
                          continue;
                        auto A = sign * names[id], B = T - A;
                        if (!address.count(abs(B)))
                          continue;
                        int ib = address.at(abs(B));
                        if (ib == v || ib == w || ib == z || ib == id)
                          continue;
                        if (!shortT &&
                            find(need.begin(), need.end(), ib) == need.end())
                          continue;
                        // Normalize the crossing sign of T to plus.
                        M m = b | a.deps[id] | a.deps[ib] |
                              lookup(A + (shortT ? -V : V)) | lookup(B + W);
                        if (m != absent)
                          score(16, tail, m);
                        if (shortT) {
                          m = b | a.deps[id] | a.deps[ib] | lookup(B - V) |
                              lookup(A + W);
                          if (m != absent)
                            score(16, tail, m);
                        }
                      }
                  };
                  for (int s : {-1, 1}) {
                    if (abs(names[v] + s * names[w]) != t)
                      continue;
                    coupled(names[v] + s * names[w], names[v], false);
                    coupled(names[v], -s * names[w], true);
                    coupled(names[w], -s * names[v], true);
                  }
                }
                for (auto T : {names[v], names[w]})
                  for (auto sign : {-1, 1}) {
                    auto W = sign * (T == names[v] ? names[w] : names[v]),
                         A = T - W;
                    auto m = b | lookup(A) | lookup(T + A);
                    if (m != absent) {
                      for (auto d : {2 * A, 2 * T})
                        if ((m | lookup(d)) != absent)
                          score(13, tail, m | lookup(d));
                    }
                  }
              }
#else
              combine(2, r.three, s.three);
              combine(7, r.three, s.two);
              combine(7, s.three, r.two);
              combine(8, r.two_signs, s.three);
              combine(8, s.two_signs, r.three);
              combine(3, r.both, s.three);
              combine(3, s.both, r.three);
              combine(4, r.doubled, s.three);
              combine(4, s.doubled, r.three);
#endif
            }
          }
#ifdef XX_MIXED
          for (int z : need) {
            if (z >= w || !a.deps[z] ||
                missing != count + int(a.deps[z] == absent))
              continue;
            if (abs(names[v] + names[w]) != abs(names[z]) &&
                abs(names[v] - names[w]) != abs(names[z]))
              continue;
            M b = rest(v, w, z);
            score(10, tail, b);
            if (tail + __builtin_popcountll(b) > 27)
              continue;
            auto &t = a.reps[z];
            auto scan = [&](Rep &x, Rep &y, Rep &z) {
              for (auto i : x.two)
                for (auto j : y.two)
                  for (auto k : z.three)
                    score(11, tail, b | i | j | k);
            };
            scan(r, s, t);
            scan(s, t, r);
            scan(t, r, s);
          }
          continue;
#endif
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
#endif
    }
  }
#ifdef XXI_FOUR
  for (int k = 0; k < 2; k++)
#elif defined(XX_MIXED)
  for (int k = 9; k < 17; k++)
#else
  for (int k = 0; k < 9; k++)
#endif
    cout << best[k] << " " << counts[k] << "\n";
}
