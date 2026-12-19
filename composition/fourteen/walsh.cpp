// Add one new raw form and rederive any subset of the original
// gates using it. Topological ordering rules out circular recipes.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <functional>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using V = array<int, 8>;
using Op = array<int, 3>;
using M = uint64_t;
struct Plan {
  int tail;
  vector<int> needs;
};
vector<Plan> plans;
struct Winner {
  int price = 100, plan = -1, raw = 0, live = 0;
  vector<Op> rules;
  void offer(int cost, int i, int h, int n, const vector<Op> &ops) {
    if (cost < price) {
      price = cost;
      plan = i;
      raw = h;
      live = n;
      rules = ops;
    }
  }
  void emit() {
    cout << price << " " << plan << " " << raw << " " << live;
    for (auto op : rules)
      for (int v : op)
        cout << " " << v;
    cout << "\n";
  }
};
Winner best[4];
long long generated = 0, variants = 0, cycles = 0, scored = 0;
int canon(V &a) {
  for (int x : a)
    if (x) {
      if (x > 0)
        return 1;
      for (int &y : a)
        y = -y;
      return -1;
    }
  return 0;
}
using Queries = map<M, pair<int, int>>;
void price(int h, const vector<V> &catalog) {
  int n;
  cin >> n;
  assert(n + 1 < 64);
  vector<V> form(n + 1);
  vector<int> here(catalog.size());
  map<V, int> names;
  for (int i = 0; i < (int)catalog.size(); i++)
    names[catalog[i]] = i;
  for (int i = 1; i <= n; i++) {
    int ref;
    cin >> ref;
    form[i] = catalog[abs(ref) - 1];
    if (ref < 0)
      for (int &x : form[i])
        x = -x;
    here[abs(ref) - 1] = i;
  }
  vector<Op> ops(n + 2);
  for (int i = 9; i <= n; i++)
    for (auto &x : ops[i])
      cin >> x;
  map<V, vector<Op>> ways;
  auto offer = [&](V v, Op op) {
    int s = canon(v);
    if (!s || (names.count(v) && here[names.at(v)]))
      return;
    op[0] *= s;
    op[1] *= s;
    ways[v].push_back(op);
  };
  for (int i = 1; i <= n; i++) {
    V v = form[i];
    bool exact = true;
    for (auto &x : v) {
      if (x % 2)
        exact = false;
      x /= 2;
    }
    if (exact)
      offer(v, {i, 0, -1});
    for (int j = 1; j <= i; j++)
      for (int s : {1, -1}) {
        for (int k = 0; k < 8; k++)
          v[k] = form[i][k] + s * form[j][k];
        offer(v, {i, s * j, 0});
      }
  }
  vector<Queries> need(catalog.size() + 1);
  for (int i = 0; i < (int)plans.size(); i++) {
    int miss = 0;
    M mask = 0;
    for (int id : plans[i].needs) {
      if (!here[id]) {
        if (miss) {
          miss = -1;
          break;
        }
        miss = 1 + id;
      } else if (here[id] > 8)
        mask |= 1ULL << here[id];
    }
    if (miss < 0)
      continue;
    int tail = plans[i].tail;
    if (tail + __builtin_popcountll(mask) + (miss != 0) > 30)
      continue;
    auto &q = need[miss];
    if (!q.count(mask) || q[mask].first > tail)
      q[mask] = {tail, i};
  }
  int x = n + 1;
  auto score = [&](const Queries &q, bool extra, M changed) {
    if (q.empty() && need[0].empty())
      return;
    M deps[64] = {}, ready = 511;
    int remaining = n - 8 + extra;
    while (remaining) {
      int old = remaining;
      for (int i = 9; i <= n + extra; i++)
        if (!(ready >> i & 1)) {
          int j = abs(ops[i][0]), k = abs(ops[i][1]);
          if ((ready >> j & 1) && (ready >> k & 1)) {
            ready |= 1ULL << i;
            deps[i] = deps[j] | deps[k] | (1ULL << i);
            remaining--;
          }
        }
      if (remaining == old) {
        cycles++;
        return;
      }
    }
    variants++;
    auto test = [&](const Queries &list, bool required) {
      for (auto &[mask, r] : list) {
        M used = required ? deps[x] : 0;
        for (M v = mask; v; v &= v - 1)
          used |= deps[__builtin_ctzll(v)];
        int count = __builtin_popcountll(used & changed);
        if (extra && !(used >> x & 1))
          continue;
        scored++;
        int val = r.first + __builtin_popcountll(used);
        best[0].offer(val, r.second, h, count, ops);
        if (!extra)
          best[1].offer(val, r.second, h, count, ops);
        if (count)
          best[2].offer(val, r.second, h, count, ops);
        if (count > 1)
          best[3].offer(val, r.second, h, count, ops);
      }
    };
    test(need[0], false);
    if (extra)
      test(q, true);
  };
  score(need[0], false, 0);
  for (auto &[v, choices] : ways) {
    int key = names.count(v) ? 1 + names[v] : 0;
    // A value with just one recipe can only feed one of its
    // own parents, a cycle. Keep it when requested directly.
    if (choices.size() == 1 && (!key || need[key].empty()))
      continue;
    for (auto start : choices) {
      ops[x] = start;
      vector<pair<int, Op>> alternatives;
      auto add = [&](int i, Op op) {
        if (i > 8 && i != abs(start[0]) && i != abs(start[1]))
          alternatives.push_back({i, op});
      };
      for (auto [a, b, d] : choices) {
        int i = abs(a), j = abs(b), s = a > 0 ? 1 : -1, t = b > 0 ? 1 : -1;
        if (d)
          add(i, {s * x, s * x, 0});
        else if (i == j)
          add(i, {s * x, 0, -1});
        else {
          add(i, {s * x, -s * b, 0});
          add(j, {t * x, -t * a, 0});
        }
      }
      // Empty extra requirements still allow refeeding ordinary boundaries.
      Queries empty;
      const Queries &missing = key ? need[key] : empty;
      function<void(size_t, M)> visit = [&](size_t k, M changed) {
        if (k == alternatives.size()) {
          if (!changed && missing.empty())
            return;
          generated++;
          score(missing, true, changed);
          return;
        }
        visit(k + 1, changed);
        auto [i, op] = alternatives[k];
        if (!(changed >> i & 1)) {
          auto old = ops[i];
          ops[i] = op;
          visit(k + 1, changed | (1ULL << i));
          ops[i] = old;
        }
      };
      visit(0, 0);
    }
  }
}
int main() {
  int m, n, k;
  cin >> m >> n >> k;
  vector<V> catalog(m);
  for (auto &v : catalog)
    for (auto &x : v)
      cin >> x;
  plans.resize(n);
  for (auto &p : plans) {
    int q;
    cin >> p.tail >> q;
    p.needs.resize(q);
    for (auto &i : p.needs)
      cin >> i;
  }
  for (int i = 0; i < k; i++)
    price(i, catalog);
  cout << generated << " " << variants << " " << cycles << " " << scored
       << "\n";
  for (auto &w : best)
    w.emit();
}
