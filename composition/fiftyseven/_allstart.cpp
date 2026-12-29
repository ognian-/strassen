// Paired compiler languages on a single program. A and B have their own
// reserves throughout. Both sides are projected only at observation time.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <deque>
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>
using namespace std;
using Z = uint64_t;
using Edge = pair<int, int>;
using Row = vector<Edge>;
constexpr int M = 1024;
static Z askey(int a, int b) { return (Z(a) << 32) + b; }
static int read(int side, int letter) { return side ? letter % M : letter / M; }
static int mark(int side, int letter, int v) {
  return side ? letter / M * M + v : v * M + letter % M;
}
struct One {
  vector<Z> symbol;
  vector<Row> nodes;
  int all, groups[3];
  void setup() {
    int n, k;
    cin >> k >> n >> all >> groups[0] >> groups[1] >> groups[2];
    assert(cin && k <= M && n < 1 << 20);
    symbol.resize(k);
    nodes.resize(n);
    for (auto &x : symbol)
      cin >> x;
    for (int j = 2; j < n; ++j) {
      int h;
      cin >> h;
      for (int l = 0; l < h; ++l) {
        int a, b;
        cin >> a >> b;
        assert(cin && b < j);
        nodes[j].emplace_back(a, b);
      }
      assert(is_sorted(nodes[j].begin(), nodes[j].end()));
    }
  }
} G[2];
struct Node {
  Z count;
  int link;
  Row arcs;
};
struct Lang {
  deque<Node> nodes{{0, -1, {}}, {1, -1, {}}};
  vector<int> buckets;
  unordered_map<Z, int> pairs, stepmemo;
  unordered_map<Z, Z> common;
  size_t edges = 0;
  int limit;
  explicit Lang(int limit) : buckets(1 << 20, -1), limit(limit) {}
  int add(Row a) {
    if (a.empty())
      return 0;
    Z h = 0, size = 0;
    int prev = -1;
    for (auto [i, u] : a) {
      assert(i > prev && u > 0);
      prev = i;
      h = (h + askey(u, i)) * 0x9e3779b97f4a7c15ull;
      size += nodes[u].count;
    }
    int j = (h ^ (h >> 32)) & (buckets.size() - 1);
    for (int k = buckets[j]; k >= 0; k = nodes[k].link)
      if (a == nodes[k].arcs)
        return k;
    if ((int)nodes.size() > limit || edges > size_t(8) * limit) {
      cout << "limit " << nodes.size() << " " << edges << endl;
      exit(4);
    }
    edges += a.size();
    nodes.push_back({size, buckets[j], move(a)});
    return buckets[j] = int(nodes.size()) - 1;
  }
  int join(int a, int b) {
    if (!a || a == b)
      return b;
    if (!b)
      return a;
    if (b < a)
      swap(a, b);
    Z key = askey(a, b);
    if (auto q = pairs.find(key); q != pairs.end())
      return q->second;
    Row s;
    const auto &x = nodes[a].arcs, &y = nodes[b].arcs;
    size_t i = 0, j = 0;
    while (i < x.size() || j < y.size()) {
      if (i == x.size() || (j < y.size() && y[j].first < x[i].first))
        s.push_back(y[j++]);
      else if (j == y.size() || x[i].first < y[j].first)
        s.push_back(x[i++]);
      else {
        s.emplace_back(x[i].first, join(x[i].second, y[j].second));
        ++i;
        ++j;
      }
    }
    return pairs[key] = add(move(s));
  }
  int nested(int u, int v) {
    if (u == 1)
      return 1;
    Z key = askey(u, v);
    if (auto q = stepmemo.find(key); q != stepmemo.end())
      return q->second;
    Row a;
    for (auto [i, x] : G[0].nodes[u])
      for (auto [j, y] : G[1].nodes[v])
        if (!(G[1].symbol[j] & ~G[0].symbol[i]))
          if (int z = nested(x, y))
            a.emplace_back(i * M + j, z);
    return stepmemo[key] = add(move(a));
  }
  // mode 0 means no difference yet, 1 means no further difference.
  // A value >=2 denotes the two changing bits on the live interval.
  int walk(int u, int g, int mode, int side) {
    if (u == 1)
      return 1;
    assert(g > 1 && u > 1);
    Z key = (Z(u) << 34) + (Z(g) << 13) + mode;
    if (auto p = stepmemo.find(key); p != stepmemo.end())
      return p->second;
    Row items;
    const One &d = G[side];
    for (auto [p, r] : nodes[u].arcs) {
      int a = read(side, p);
      Z x = d.symbol[a];
      for (auto [b, t] : d.nodes[g]) {
        int next = mode;
        if (a == b)
          next = int(mode != 0);
        else {
          if (mode == 1)
            continue;
          Z y = d.symbol[b];
          if (__builtin_popcountll(x ^ y) != 2)
            continue;
          assert((x & ~y) && (y & ~x));
          int j = __builtin_ctzll(x & ~y), k = __builtin_ctzll(y & ~x);
          next = 2 + 64 * j + k;
          if (mode && mode != next)
            continue;
        }
        if (int v = walk(r, t, next, side))
          items.emplace_back(mark(side, p, b), v);
      }
    }
    sort(items.begin(), items.end());
    Row out;
    for (auto [a, v] : items) {
      if (out.empty() || out.back().first != a)
        out.emplace_back(a, v);
      else
        out.back().second = join(out.back().second, v);
    }
    return stepmemo[key] = add(move(out));
  }
  int step(int u, int side, int t, int mode = 0) {
    if (!u)
      return 0;
    stepmemo.clear();
    pairs.clear();
    return walk(u, t, mode, side);
  }
  Z meet(int a, int b) {
    if (a == b)
      return nodes[a].count;
    if (!a || !b)
      return 0;
    Z key = askey(a, b);
    if (auto q = common.find(key); q != common.end())
      return q->second;
    const Row &x = nodes[a].arcs, &y = nodes[b].arcs;
    size_t i = 0, j = 0;
    Z s = 0;
    while (i < x.size() && j < y.size()) {
      if (x[i].first == y[j].first) {
        s += meet(x[i].second, y[j].second);
        ++i;
        ++j;
      } else if (x[i].first < y[j].first)
        ++i;
      else
        ++j;
    }
    return common[key] = s;
  }
  void gap(int a, int b) {
    if (a == 1) {
      assert(!b);
      return;
    }
    auto &y = nodes[b].arcs;
    size_t j = 0;
    for (auto [k, v] : nodes[a].arcs) {
      while (j < y.size() && y[j].first < k)
        ++j;
      int q = j < y.size() && y[j].first == k ? y[j].second : 0;
      if (meet(v, q) < nodes[v].count) {
        cout << " " << G[0].symbol[k / M] << " " << G[1].symbol[k % M];
        gap(v, q);
        return;
      }
    }
    assert(false);
  }
  int copy_node(const Lang &other, vector<int> &remap, int a) {
    if (a < 2)
      return a;
    if (remap[a])
      return remap[a];
    Row r;
    for (auto [j, w] : other.nodes[a].arcs)
      r.emplace_back(j, copy_node(other, remap, w));
    return remap[a] = add(move(r));
  }
};
int main(int argc, char **argv) {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  assert(argc == 4 || argc == 5);
  int first = atoi(argv[1]), limit = atoi(argv[2]), h = atoi(argv[3]);
  G[0].setup();
  G[1].setup();
  Lang *L = new Lang(limit);
  int A = L->nested(G[0].groups[2], G[1].groups[2]);
  int B = 0;
  vector<int> exact[2], prep[2];
  for (int i = 0; i <= h; ++i) {
    if (i)
      A = L->step(A, first, G[first].all);
    int c = L->step(A, first, G[first].groups[2], 1);
    B = L->join(c, L->step(B, 1 - first, G[1 - first].all));
    cout << "level " << i << " " << L->nodes[A].count << " "
         << L->nodes[B].count;
    for (int j : {0, 1}) {
      int r = L->step(B, first, G[first].groups[j ^ first], 1);
      int m = L->step(r, 1 - first, G[1 - first].groups[1 ^ j ^ first], 1);
      exact[j].push_back(m);
      if (i < 4)
        assert(!m);
      int y = m;
      if (i > 4) {
        int u = L->step(prep[j].back(), 0, G[0].groups[j]);
        int v = L->step(prep[j].back(), 1, G[1].groups[1 - j]);
        y = L->join(u, v);
        assert(L->meet(y, m) == L->nodes[y].count);
      }
      prep[j].push_back(y);
      cout << " " << L->nodes[m].count << " " << L->nodes[y].count;
    }
    cout << " " << L->nodes.size() << " " << L->edges << endl;
    if (L->nodes.size() > 250000) {
      Lang *N = new Lang(limit);
      vector<int> remap(L->nodes.size());
      A = N->copy_node(*L, remap, A);
      B = N->copy_node(*L, remap, B);
      for (int j = 0; j < 2; ++j) {
        for (int &q : exact[j])
          q = N->copy_node(*L, remap, q);
        for (int &q : prep[j])
          q = N->copy_node(*L, remap, q);
      }
      delete L;
      L = N;
    }
  }
  for (int j = 0; j < 2; ++j) {
    for (int a = 4; a <= h; ++a) {
      cout << "meet " << j << " " << a;
      for (int b = 4; b <= h; ++b)
        cout << " " << L->meet(exact[j][a], prep[j][b]);
      cout << "\n";
    }
    for (int a = 4; a <= h; ++a) {
      int x = exact[j][a], y = prep[j][a];
      if (x != y) {
        cout << "gap " << j << " " << a;
        L->gap(x, y);
        cout << "\n";
      }
    }
  }
  if (argc == 5) {
    Lang table(limit);
    vector<int> remap(L->nodes.size());
    cout << "index";
    for (int j : {0, 1})
      for (auto *r : {&exact[j], &prep[j]})
        for (int a = 4; a <= h; ++a)
          cout << " " << table.copy_node(*L, remap, r->at(a));
    cout << "\n";
    for (int i = 2; i < int(table.nodes.size()); ++i) {
      cout << "state";
      for (auto [x, v] : table.nodes[i].arcs)
        cout << " " << x << " " << v;
      cout << "\n";
    }
  }
  delete L;
  return 0;
}
