// Positive insertion on price-three ideals. Six arms additionally allow
// one clear, before or after any of the positive commands.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
using U = unsigned long long;
using M = __uint128_t;
struct Hash {
  size_t operator()(M x) const {
    return U(x) ^ (U(x >> 64) * 0xa0761d6478bd642full);
  }
};
int pc(M m) { return __builtin_popcountll(m) + __builtin_popcountll(m >> 64); }
int bit(M m) {
  return U(m) ? __builtin_ctzll(m) : 64 + __builtin_ctzll(m >> 64);
}
M one(int i) { return M(1) << i; }
struct Sum {
  M hi, lo;
  bool operator<(Sum v) const { return hi != v.hi ? hi < v.hi : lo < v.lo; }
  void add(Sum v) {
    lo += v.lo;
    hi += v.hi + (lo < v.lo);
  }
};
template <class T> vector<int> codes(const vector<T> &values) {
  map<T, int> used;
  vector<int> out;
  for (auto &v : values)
    out.push_back(used.emplace(v, used.size()).first->second);
  return out;
}
int size_(const vector<int> &a) { return *max_element(a.begin(), a.end()) + 1; }
template <int W> struct Panel {
  static constexpr int N = 1 << W;
  array<M, N> high{}, low{}, parents{};
  vector<M> masks;
  unordered_map<M, int, Hash> idx;
  vector<int> active;
  vector<vector<int>> edges;
  vector<vector<M>> labels;
  vector<vector<int>> classes;
  vector<vector<int>> price_levels;
  int n;
  int add(M m) {
    auto p = idx.emplace(m, masks.size());
    if (p.second)
      masks.push_back(m);
    return p.first->second;
  }
  int id(M m) const {
    auto it = idx.find(m);
    return it == idx.end() ? 0 : it->second;
  }
  vector<int> refine(const vector<int> &old) const {
    // Intern entire transition rows by sorting indices. Comparisons are exact.
    vector<int> order(masks.size()), ret(masks.size());
    for (int i = 0; i < int(order.size()); i++)
      order[i] = i;
    auto cmp = [&](int a, int b) {
      if (old[a] != old[b])
        return old[a] < old[b];
      for (auto &e : edges)
        if (old[e[a]] != old[e[b]])
          return old[e[a]] < old[e[b]];
      return false;
    };
    sort(order.begin(), order.end(), cmp);
    int k = 0;
    for (int i = 0; i < int(order.size()); i++) {
      if (i && cmp(order[i - 1], order[i]))
        k++;
      ret[order[i]] = k;
    }
    return ret;
  }
  void measure(int signal) {
    auto &v = labels[signal];
    vector<Sum> sums;
    for (auto x : v)
      sums.push_back({0, x});
    for (auto &e : edges) {
      auto latest = sums;
      for (int i = 0; i < int(v.size()); i++)
        sums[i].add(latest[e[i]]);
    }
    auto base = codes(v);
    int depth = 0, truth = size_(base);
    while (truth < int(v.size())) {
      auto t = refine(base);
      if (size_(t) == truth)
        break;
      truth = size_(t);
      base = move(t);
      depth++;
    }
    classes.push_back(base);
    auto layer = codes(sums);
    vector<int> curve;
    int first = -1;
    while (true) {
      vector<pair<int, M>> marked;
      for (int i = 0; i < int(v.size()); i++)
        marked.push_back({layer[i], v[i]});
      auto both = codes(marked);
      if (!signal)
        price_levels.push_back(both);
      if (first < 0 && size_(both) == truth)
        first = curve.size() / 2;
      curve.push_back(size_(layer));
      curve.push_back(size_(both));
      if (size_(layer) == truth)
        break;
      auto t = refine(layer);
      assert(size_(t) > size_(layer) && size_(t) <= truth);
      layer = move(t);
    }
    cout << " " << depth << " " << first << " " << curve.size();
    for (int x : curve)
      cout << " " << x;
  }
  void decision() {
    // Given a price fibre, compare the cost, one common choice, and all ties.
    for (auto &level : price_levels) {
      int k = size_(level);
      vector<M> valid(k, ~M(0)), all(k), cost(k);
      vector<int> split(k), changed(k);
      for (int i = 1; i <= n; i++) {
        int z = level[i];
        if (cost[z] && cost[z] != labels[1][i])
          changed[z] = 1;
        cost[z] = labels[1][i];
        if (all[z] && all[z] != labels[3][i])
          split[z] = 1;
        all[z] = labels[3][i];
        valid[z] &= labels[3][i];
      }
      cout << " " << count(changed.begin(), changed.end(), 1) << " "
           << count(valid.begin(), valid.end(), 0) << " "
           << count(split.begin(), split.end(), 1);
    }
  }
  vector<U> extension;
  U visits = 0;
  void extend(U m, U candidates) {
    extension.push_back(m);
    visits++;
    while (candidates) {
      int b = bit(candidates);
      candidates &= candidates - 1;
      if ((parents[b] & m) == parents[b])
        extend(m | (U(1) << b), candidates);
    }
  }
  void clear() {
    // For some j, deleting every face containing j lands inside a live ideal y.
    // Enumerate exactly such predecessors. All other histories map to the
    // same absorbing class even when the undo is available.
    for (int i = 1; i < int(masks.size()); i++) {
      U s = masks[i];
      extension.push_back(s);
      for (int j = 1; j < N; j++)
        if (!(s >> j & 1) && (s & parents[j]) == parents[j])
          extend(s | (U(1) << j), high[j] ^ one(j));
    }
    sort(extension.begin(), extension.end());
    extension.erase(unique(extension.begin(), extension.end()),
                    extension.end());
    cout << " " << visits << " " << extension.size();
    // Compare with a preannounced clear address. Its exact congruence
    // retains only the original class and this one labelled successor.
    // Also test a single *undisclosed* clear after arrival. Price at
    // read time is public so safe outcomes need no repair.
    array<array<unordered_set<U>, N>, 4> known;
    for (int j = 1; j < N; j++)
      for (int k = 0; k < 4; k++) {
        auto &q = classes[k];
        known[k][j].insert((U(q[0]) << 32) | q[0]);
      }
    int multiple = 0, different = 0, split = 0, disjoint = 0;
    U example = 0;
    for (U m : extension) {
      int i = id(m), price = 0, count = 0;
      U choices = ~U(0), last = 0;
      bool change = false, other = false;
      for (U y = i ? ~U(1) : m & ~U(1); y; y &= y - 1) {
        int j = bit(y);
        int t = id(m & ~high[j]);
        if (!t && !i)
          continue;
        for (int k = 0; k < 4; k++) {
          auto &q = classes[k];
          known[k][j].insert((U(q[i]) << 32) | q[t]);
        }
        if (!t || t > n)
          continue;
        count++;
        if (price && labels[1][t] != unsigned(price))
          change = true;
        price = labels[1][t];
        if (last && labels[3][t] != last)
          other = true;
        last = labels[3][t];
        choices &= last;
      }
      multiple += count >= 2;
      different += change;
      split += other;
      if (!choices) {
        disjoint++;
        if (!example)
          example = m;
      }
    }
    for (auto &k : known)
      for (int j = 1; j < N; j++)
        cout << " " << k[j].size();
    cout << " " << multiple << " " << different << " " << split << " "
         << disjoint << " " << example;
    for (int signal = 0; signal < 4; signal++) {
      auto &q = classes[signal];
      unordered_map<U, int> trie;
      unordered_map<int, U> seen;
      int seed = 0;
      U witness[3] = {};
      for (U m : extension) {
        int start = q[id(m)], node = start;
        for (U y = m & ~U(1); y; y &= y - 1) {
          int j = bit(y);
          int v = q[id(m & ~high[j])];
          if (v == start)
            continue;
          U key = (U(node) << 32) | (U(v) << 6) | j;
          auto r = trie.emplace(key, int(q.size()) + trie.size());
          node = r.first->second;
        }
        if (!seed && seen.count(node) == 0) {
          // Look for a strict split of the dead class.
          if (start == q[0]) {
            for (int j = 1; j < N; j++)
              if (q[id(m & ~high[j])] != q[0]) {
                // Compare with the full ideal if it remains dead after this
                // undo.
                if (!id(U(~U(0)) & ~high[j])) {
                  witness[0] = m;
                  witness[1] = ~U(0);
                  witness[2] = j;
                  seed = 1;
                  break;
                }
              }
          }
        }
        seen.emplace(node, m);
      }
      // The full ideal is dead after every undo in these catalogues.
      for (int j = 1; j < N; j++)
        assert(!id(U(~U(0)) & ~high[j]));
      assert(!seen.count(q[0]));
      cout << " " << seen.size() + 1 << " " << trie.size();
      for (auto v : witness)
        cout << " " << v;
    }
  }
  void run() {
    for (int i = 0; i < N; i++)
      for (int j = 0; j < N; j++)
        if ((i & j) == j) {
          high[j] |= one(i);
          low[i] |= one(j);
          if (pc(i ^ j) == 1)
            parents[i] |= one(j);
        }
    add(0);
    M visible = 0;
    cin >> n;
    for (int i = 1; i <= n; i++) {
      U lo, hi;
      cin >> lo >> hi;
      M m = M(hi) << 64 | lo;
      assert(m && add(m) == i);
      visible |= m;
    }
    for (int i = 1; i < int(masks.size()); i++) {
      M m = masks[i];
      for (M y = m & ~M(1); y; y &= y - 1) {
        int j = bit(y);
        if ((m & high[j]) == one(j))
          add(m ^ one(j));
      }
    }
    int count = masks.size();
    vector<int> coord(N, -1);
    for (int j = 1; j < N; j++)
      if ((visible >> j) & 1) {
        coord[j] = active.size();
        active.push_back(j);
        edges.emplace_back(count);
        auto &e = edges.back();
        for (int i = 1; i < count; i++)
          e[i] = id(masks[i] | low[j]);
      }
    labels.assign(4, vector<M>(count));
    for (int i = 1; i <= n; i++) {
      int cost = 200;
      for (int j = 1; j < N; j++) {
        int target = coord[j] < 0 ? 0 : edges[coord[j]][i];
        if (!target || target > n) {
          int fee = pc(low[j] & ~masks[i]);
          if (fee < cost) {
            cost = fee;
            labels[2][i] = j;
            labels[3][i] = 0;
          }
          if (fee == cost)
            labels[3][i] |= one(j);
        }
      }
      assert(cost > 0 && cost < 200);
      labels[0][i] = 1;
      labels[1][i] = cost;
    }
    cout << count << " " << active.size();
    for (int i = 0; i < 4; i++)
      measure(i);
    decision();
    if constexpr (W == 6)
      clear();
    cout << "\n";
  }
};
int main() {
  int w, n;
  cin >> w >> n;
  for (int k = 0; k < n; k++) {
    if (w == 6) {
      Panel<6> p;
      p.run();
    } else {
      Panel<7> p;
      p.run();
    }
  }
}
