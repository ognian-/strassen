// Two new values, including dependent recipes, with acyclic refeeding.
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
void price(bool run, int h, const vector<V> &catalog) {
  int n;
  cin >> n;
  assert(n + 2 < 64);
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
  vector<Op> ops(n + 3);
  for (int i = 9; i <= n; i++)
    for (auto &x : ops[i])
      cin >> x;
  if (!run)
    return;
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
  int x = n + 1, y = n + 2;
  map<pair<int, int>, Queries> needed;
  vector<bool> requested(catalog.size() + 1);
  for (int i = 0; i < (int)plans.size(); i++) {
    M mask = 0;
    int a = 0, b = 0;
    bool many = false;
    for (int id : plans[i].needs) {
      if (!here[id]) {
        if (a) {
          many = true;
          break;
        }
        a = b;
        b = id + 1;
      } else if (here[id] > 8)
        mask |= 1ULL << here[id];
    }
    int t = plans[i].tail;
    if (many || t + __builtin_popcountll(mask) + 2 > 28)
      continue;
    if (a > b)
      swap(a, b);
    requested[a] = requested[b] = true;
    auto &q = needed[{a, b}];
    if (!q.count(mask) || q[mask].first > t)
      q[mask] = {t, i};
  }
  requested[0] = false;
  auto id = [&](const V &v) {
    auto it = names.find(v);
    return it == names.end() ? 0 : it->second + 1;
  };
  auto enough = [&](const V &v, const vector<Op> &opts) {
    return opts.size() > 1 || requested[id(v)];
  };
  using Map = map<V, vector<Op>>;
  vector<Map::iterator> active;
  for (auto it = ways.begin(); it != ways.end(); it++)
    if (enough(it->first, it->second))
      active.push_back(it);
  const M xx = 1ULL << x, yy = 1ULL << y;
  const vector<Op> empty;
  for (auto &[u, X] : ways) {
    Map cross;
    auto add = [&](V v, Op op) {
      int s = canon(v);
      if (!s || v == u || (id(v) && here[id(v) - 1]))
        return;
      op[0] *= s;
      op[1] *= s;
      cross[v].push_back(op);
    };
    V v = u;
    bool half = true;
    for (int &z : v) {
      half &= !(z % 2);
      z /= 2;
    }
    if (half)
      add(v, {x, 0, -1});
    for (int i = 1; i <= x; i++)
      for (int s : {1, -1}) {
        for (int k = 0; k < 8; k++)
          v[k] = u[k] + s * (i == x ? u[k] : form[i][k]);
        add(v, {x, s * i, 0});
      }
    auto pairPlans = [&](const V &v, const vector<Op> &Y,
                         const vector<Op> &both) {
      int first = id(u), second = id(v);
      if (Y.size() + both.size() < 2 && !requested[second])
        return;
      struct Demand {
        M mask, newbits;
        int tail, plan;
      };
      vector<Demand> qs;
      auto include = [&](int a, int b, M use) {
        if (a > b)
          swap(a, b);
        auto it = needed.find({a, b});
        if (it != needed.end())
          for (auto &[m, p] : it->second)
            qs.push_back({m, use, p.first, p.second});
      };
      include(0, 0, 0);
      if (first)
        include(0, first, xx);
      if (second)
        include(0, second, yy);
      if (first && second)
        include(first, second, xx | yy);
      vector<pair<int, Op>> alternatives;
      auto inverse = [&](int r, const vector<Op> &src) {
        auto offer = [&](int i, Op op) {
          if (i > 8 && i <= n)
            alternatives.push_back({i, op});
        };
        for (auto [a, b, d] : src) {
          int i = abs(a), j = abs(b), s = a > 0 ? 1 : -1, t = b > 0 ? 1 : -1;
          if (d)
            offer(i, {s * r, s * r, 0});
          else if (i == j)
            offer(i, {s * r, 0, -1});
          else {
            offer(i, {s * r, -s * b, 0});
            offer(j, {t * r, -t * a, 0});
          }
        }
      };
      inverse(x, X);
      inverse(y, Y);
      inverse(y, both);
      for (auto sx : X)
        for (auto starts : {&Y, &both}) {
          if (starts == &Y && !(u < v))
            continue;
          for (auto sy : *starts) {
            ops[x] = sx;
            ops[y] = sy;
            auto parents = [](Op t) {
              return ((1ULL << abs(t[0])) | (1ULL << abs(t[1]))) & ~511ULL;
            };
            M px = parents(sx), py = parents(sy);
            bool chain = py & xx;
            M fixed = px | py | xx | yy;
            auto visit = [&](auto &&self, int pos, M changed, M feed) -> void {
              if (pos < (int)alternatives.size()) {
                self(self, pos + 1, changed, feed);
                auto [i, op] = alternatives[pos];
                M z = parents(op) & (xx | yy);
                if ((changed >> i & 1) || ((z & xx) && (px >> i & 1)) ||
                    ((z & yy) && ((py | (chain ? px : 0)) >> i & 1)))
                  return;
                auto tmp = ops[i];
                ops[i] = op;
                self(self, pos + 1, changed | (1ULL << i), feed | z);
                ops[i] = tmp;
                return;
              }
              if (!(feed & yy) && !requested[second])
                return;
              if (!(feed & xx) && !chain && !requested[first])
                return;
              generated++;
              M ready = 511, deps[64] = {};
              while (!(ready == ((1ULL << (y + 1)) - 1))) {
                M old = ready;
                for (int i = 9; i <= y; i++)
                  if (!(ready >> i & 1)) {
                    int j = abs(ops[i][0]), k = abs(ops[i][1]);
                    if ((ready >> j & 1) && (ready >> k & 1)) {
                      ready |= 1ULL << i;
                      deps[i] = deps[j] | deps[k] | (1ULL << i);
                    }
                  }
                if (ready == old) {
                  cycles++;
                  return;
                }
              }
              variants++;
              M lower = deps[x] | deps[y];
              for (auto q : qs) {
                if (q.tail + __builtin_popcountll(lower | q.mask) > 28)
                  continue;
                M used = (q.newbits & xx ? deps[x] : 0) |
                         (q.newbits & yy ? deps[y] : 0);
                for (M z = q.mask; z; z &= z - 1)
                  used |= deps[__builtin_ctzll(z)];
                if ((used & fixed) != fixed)
                  continue;
                scored++;
                int price = q.tail + __builtin_popcountll(used),
                    count = __builtin_popcountll(used & changed);
                best[0].offer(price, q.plan, h, count, ops);
                best[1 + chain].offer(price, q.plan, h, count, ops);
                if (count >= 2)
                  best[3].offer(price, q.plan, h, count, ops);
              }
            };
            visit(visit, 0, 0, 0);
          }
        }
    };
    // A gate with only one defining equation cannot feed its own
    // parents. It must be requested or participate in a cross equation.
    if (enough(u, X))
      for (auto it : active)
        if (u < it->first && !cross.count(it->first))
          pairPlans(it->first, it->second, empty);
    for (auto &[v, eqs] : cross) {
      auto it = ways.find(v);
      pairPlans(v, it == ways.end() ? empty : it->second, eqs);
    }
  }
}
int main(int argc, char **argv) {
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
    price(i % atoi(argv[2]) == atoi(argv[1]), i, catalog);
  cout << generated << " " << variants << " " << cycles << " " << scored
       << "\n";
  for (auto &w : best)
    w.emit();
}
