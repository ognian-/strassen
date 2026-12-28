// Full signed states and pair residuals. Hashing only selects a bucket.
#include "../fiftythree/loans.hpp"
#include <deque>
#include <set>
#include <unordered_map>
using namespace loans;
namespace {
constexpr int N = 310;
constexpr int H = 64;
constexpr int INF = 10000000;
struct Hash {
  size_t operator()(const State &s) const {
    size_t r = s.k * 64 + s.n;
    for (int j = 0; j < s.n + s.m; ++j)
      r = (r ^ (s.v[j] + 1)) * 0x9e3779b97f4a7c15ull;
    return r ^ (r >> 37);
  }
};
struct Same {
  bool operator()(const State &a, const State &b) const {
    return a.k == b.k && a.n == b.n && a.m == b.m &&
           equal(a.v, a.v + a.n + a.m, b.v);
  }
};
struct Arc {
  int v, label, cost;
};
using Graph = vector<vector<Arc>>;

vector<int> distances(const Graph &G, int root) {
  vector<int> d(G.size(), INF);
  vector<bool> seen(G.size());
  deque<int> q{root};
  d[root] = 0;
  while (!q.empty()) {
    int u = q.front();
    q.pop_front();
    seen[u] = false;
    for (Arc e : G[u])
      if (d[e.v] > d[u] + e.cost) {
        d[e.v] = d[u] + e.cost;
        assert(d[e.v] > -INF / 2);
        if (!seen[e.v]) {
          q.push_back(e.v);
          seen[e.v] = true;
        }
      }
  }
  for (int u = 0; u < int(G.size()); ++u)
    for (Arc e : G[u])
      assert(d[e.v] <= d[u] + e.cost);
  return d;
}

struct Item {
  array<int8_t, N> r{};
  int x, next, cost, depth;
};
struct Search {
  vector<int> heads;
  deque<Item> history;
  static constexpr int bins = 1 << 20;
  Search() : heads(bins, -1) {}
  int locate(const Item &u) const {
    size_t a = u.x;
    for (auto v : u.r)
      a = (a + v) * 0x9e3779b97f4a7c15ull;
    int j = (a ^ (a >> 37)) & (bins - 1);
    for (int i = heads[j]; i >= 0; i = history[i].next)
      if (history[i].x == u.x && history[i].r == u.r)
        return i;
    return ~j;
  }
  void insert(Item &u) {
    int j = locate(u);
    if (j >= 0) {
      assert(history[j].depth <= u.depth && history[j].cost <= u.cost);
      return;
    }
    j = ~j;
    u.next = heads[j];
    heads[j] = int(history.size());
    history.push_back(u);
  }
  void expand(const Graph &G, int root, const vector<int> &completion) {
    Item start{};
    start.x = root;
    insert(start);
    vector<int> counts(H + 1);
    for (int j = 0; j < int(history.size()); ++j) {
      const auto &u = history[j];
      counts[u.depth]++;
      if (u.depth == H)
        continue;
      for (const auto &[v, label, c] : G[u.x]) {
        if (u.cost + c + completion[v] > 4 * H)
          continue;
        Item t = u;
        t.x = v;
        ++t.depth;
        t.cost += c;
        t.r[abs(label) - 1] += (label > 0 ? 1 : -1);
        insert(t);
      }
    }
    for (int x : counts)
      cout << x << " ";
    cout << "\n";
  }
};
} // namespace
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  setup();
  State goal;
  goal.k = 16;
  goal.n = 31;
  for (int j = 0; j < 31; j++)
    cin >> goal.v[j];
  map<pair<int, int>, int> lookup;
  vector<int> price(N + 1);
  map<pair<int, int>, int> support;
  vector<int> index(N);
  for (int j = 1; j <= N; j++) {
    int x, y;
    cin >> x >> y >> price[j];
    assert(cin && 0 <= x && x < y && y < (1 << 22) && abs(price[j]) < 1000 &&
           join(x, y) >= 0);
    lookup[{x, y}] = j;
    int cx = column(x), cy = column(y);
    auto u = minmax(cx, cy);
    index[j - 1] =
        support.emplace(pair{u.first, u.second}, support.size()).first->second;
  }
  assert(lookup.size() == N);
  vector<State> states{{}, first};
  unordered_map<State, int, Hash, Same> ids{{first, 1}};
  int j0 = lookup.at(minmax(loan.a, loan.b));
  Graph g{{{1, j0, 2 - price[j0]}}};
  int m = 1;
  for (int j = 1; j < int(states.size()); ++j) {
    g.emplace_back();
    auto s = states[j];
    s.branches(true, [&](State &t, Move z) {
      bool open = z.n == 2;
      auto it = lookup.find(minmax(open ? z.a : z.b, open ? z.b : z.c));
      if (it == lookup.end())
        return;
      t.step();
      auto [q, fresh] = ids.emplace(t, states.size());
      if (fresh)
        states.push_back(t);
      int l = it->second;
      g[j].push_back(
          {q->second, open ? l : -l, 2 + (open ? -price[l] : price[l])});
      m++;
    });
  }
  int n = g.size(), end = ids.at(goal);
  Graph backward(n);
  for (int j = 0; j < n; ++j)
    for (auto e : g[j])
      backward[e.v].push_back({j, -e.label, e.cost});
  vector<bool> live(n);
  vector<int> reach{end};
  live[end] = true;
  for (size_t j = 0; j < reach.size(); ++j)
    for (auto e : backward[reach[j]])
      if (!live[e.v]) {
        live[e.v] = true;
        reach.push_back(e.v);
      }
  int count = 0;
  for (int j = 0; j < n; ++j) {
    erase_if(g[j], [&](Arc e) { return !live[e.v]; });
    count += g[j].size();
    if (!live[j])
      backward[j].clear();
  }
  auto f = distances(g, 0), b = distances(backward, end);
  assert(f[end] == b[0]);
  cout << n << " " << m << " " << end << " " << reach.size() << " " << count
       << " " << f[end] << " " << support.size() << "\n";
  Search U, V;
  U.expand(g, 0, b);
  V.expand(backward, end, f);
  // Compare the same physical seams after forgetting all pairs, then
  // identifying only by the two operand supports, then with full labels.
  vector<int> left(n), right(n);
  set<pair<int, array<int8_t, N>>> coarse;
  auto columns = [&](const Item &x) {
    array<int8_t, N> r{};
    for (int i = 0; i < N; ++i)
      r[index[i]] += x.r[i];
    return pair{x.x, r};
  };
  for (auto &x : U.history) {
    left[x.x]++;
    coarse.insert(columns(x));
  }
  long long pairs = 0;
  int both = 0, partial = 0, signed_matches = 0;
  for (auto &y : V.history)
    if (left[y.x]) {
      if (!right[y.x]++)
        both++;
      pairs += left[y.x];
      partial += coarse.count(columns(y));
      signed_matches += U.locate(y) >= 0;
    }
  cout << both << " " << pairs << " " << partial << " " << signed_matches
       << "\n";
  assert(!signed_matches);
}
