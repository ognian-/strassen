// Word 538. Can each missing label still be repaid after the current move?
#include "../fiftyseven/_bank.hpp"
#include <array>
#include <cstdint>
using namespace ledger;
using Bags = vector<vector<int>>;
using Z = array<int, N + 1>;

// Pick shortest continuations. h(e) is the CHANGE in the total signed
// counts if we take edge e and then use that continuation instead.
static vector<Z> route(const Tape &g) {
  vector<Z> P(g.n);
  vector<int> Q{g.finish};
  vector<bool> used(g.n);
  used[g.finish] = true;
  auto &d = g.distances[1];
  for (size_t i = 0; i < Q.size(); ++i) {
    int x = Q[i];
    for (int j : g.edges[1][x]) {
      auto e = g.E[j];
      if (used[e.a] || d[e.a] != d[x] + e.w())
        continue;
      Q.push_back(e.a);
      used[e.a] = true;
      P[e.a] = P[x];
      P[e.a][abs(e.t)] += e.t > 0 ? 1 : -1;
    }
  }
  assert(int(Q.size()) == g.n);
  return P;
}
static vector<int> back(const Tape &g, const vector<int> &seeds, int cap) {
  auto &d = g.distances[1], &b = g.distances[0];
  vector<int> score(g.n, INF);
  int limit = cap - d[g.start];
  Bags Q(limit + 1);
  auto relax = [&](int j, int extra) {
    auto e = g.E[j];
    int y = e.a;
    int z = d[e.b] + e.w() - d[y] + extra;
    if (z < score[y] && z + d[y] + b[y] <= cap) {
      assert(z >= 0 && z <= limit);
      Q[z].push_back(y);
      score[y] = z;
    }
  };
  for (int j : seeds)
    relax(j, 0);
  for (int t = 0; t <= limit; ++t) {
    auto &W = Q[t];
    for (size_t j = 0; j < W.size(); j++) {
      int x = W[j];
      if (t == score[x])
        for (int i : g.edges[1][x])
          relax(i, t);
    }
  }
  return score;
}

using Pair = pair<int, int>;
struct Word {
  uint64_t stamp;
  int vertex, depth, parent, edge, next;
};
static uint64_t label[N + 1];
struct Search {
  const Tape &g;
  int depth, cap;
  size_t stop;
  vector<vector<Pair>> h;
  vector<array<short, 3 * N + 1>> needs;
  uint64_t key = 0;
  Z delta{}, pos{}, active{};
  int len = 0;
  deque<Word> words;
  vector<int> buckets;
  long long visits = 0, sign = 0, odd = 0, duplicates = 0;
  int mode;
  void add(int i, int q) {
    key += q * label[i];
    if (!delta[i]) {
      pos[i] = len;
      active[len++] = i;
    }
    delta[i] += q;
    if (!delta[i]) {
      int k = active[--len];
      active[pos[i]] = k;
      pos[k] = pos[i];
    }
  }
  Search(const Tape &g, int d, size_t s, int mode)
      : g(g), depth(d), cap(2 * d * unit), stop(s), h(g.E.size()), needs(g.n),
        buckets(1 << (d <= 61   ? 20
                      : d == 62 ? 22
                      : d == 63 ? 24
                                : 26),
                -1),
        mode(mode) {
    auto p = route(g);
    Bags seeds(3 * N + 1);
    for (int i = 1; i <= N; i++) {
      uint64_t x = i * 0x9e3779b97f4a7c15ull;
      for (int j = 0; j < 4; j++)
        x = (x ^ (x >> 31)) * 0xbf58476d1ce4e5b9ull;
      label[i] = x;
      if (p[g.start][i])
        add(i, p[g.start][i]);
    }
    for (int j = 0; j < int(g.E.size()); ++j) {
      auto e = g.E[j];
      for (int i = 1; i <= N; i++) {
        int q =
            p[e.b][i] - p[e.a][i] + (abs(e.t) == i ? (e.t > 0 ? 1 : -1) : 0);
        if (!q)
          continue;
        h[j].emplace_back(i, q);
        seeds[q > 0 ? i : N + i].push_back(j);
        if (q % 2)
          seeds[2 * N + i].push_back(j);
      }
    }
    for (int i = 1; i <= 3 * N; i++) {
      auto D = back(g, seeds[i], cap);
      for (int x = 0; x < g.n; x++)
        needs[x][i] = min(30000, D[x]);
    }
    cout << "initial " << len << " " << cap - g.distances[1][g.start] << endl;
  }
  bool same(int j) {
    // Use the hash only for indexing, and compare the entire vector.
    Z tmp = delta;
    for (; j >= 0; j = words[j].parent) {
      int e = words[j].edge;
      if (e >= 0)
        for (auto [i, q] : h[e])
          tmp[i] -= q;
    }
    for (int i = 1; i <= N; i++)
      if (tmp[i] != origin[i])
        return false;
    return true;
  }
  Z origin{};
  bool go(int x, int slack, int l, int parent, int edge) {
    ++visits;
    if (mode)
      for (int j = 0; j < len; j++) {
        int i = active[j], q = delta[i];
        assert(q);
        if ((mode & 1) && needs[x][q < 0 ? i : N + i] > slack) {
          sign++;
          return true;
        }
        if ((mode & 2) && q % 2 && needs[x][2 * N + i] > slack) {
          odd++;
          return true;
        }
      }
    uint64_t hash = (key + x) * 0x9e3779b97f4a7c15ull;
    int a = int((hash ^ (hash >> 32)) & (buckets.size() - 1));
    for (int j = buckets[a]; j >= 0; j = words[j].next) {
      auto &w = words[j];
      if (w.stamp == key && w.vertex == x && w.depth <= l && same(j)) {
        duplicates++;
        return true;
      }
    }
    int j = words.size();
    words.push_back({key, x, l, parent, edge, buckets[a]});
    buckets[a] = j;
    if (x == g.finish && !len) {
      vector<int> path;
      for (; j > 0; j = words[j].parent)
        path.push_back(g.E[words[j].edge].t);
      reverse(path.begin(), path.end());
      cout << "witness " << path.size();
      for (int t : path)
        cout << " " << t;
      cout << endl;
      return false;
    }
    if (words.size() > stop)
      return false;
    if (l == 2 * depth)
      return true;
    auto &d = g.distances[1];
    for (int k : g.edges[0][x]) {
      auto e = g.E[k];
      int left = slack + d[x] - d[e.b] - e.w();
      if (left < 0)
        continue;
      for (auto [i, q] : h[k])
        add(i, q);
      if (!go(e.b, left, l + 1, j, k))
        return false;
      for (auto [i, q] : h[k])
        add(i, -q);
    }
    return true;
  }
  void test() {
    origin = delta;
    bool done = go(g.start, cap - g.distances[1][g.start], 0, -1, -1);
    cout << "search " << depth << " " << mode << " " << int(done) << " "
         << visits << " " << sign << " " << odd << " " << duplicates << " "
         << words.size() << endl;
  }
};
int main(int argc, char **argv) {
  assert(argc >= 4);
  Tape g;
  g.load(argv[1]);
  if (argc > 4) {
    for (auto &e : g.E)
      swap(e.a, e.b);
    swap(g.start, g.finish);
  }
  g.build();
  int depth, scale;
  cin >> depth >> scale;
  assert(depth >= 50 && depth <= 64 && scale > 0 && scale <= 100);
  unit = 1;
  if (!g.cut(2 * depth, 2 * depth, false))
    return 0;
  tariff(scale);
  if (g.cut(2 * depth * unit, 4096)) {
    Search Q(g, depth, atoll(argv[2]), atoi(argv[3]));
    Q.test();
  }
  return 0;
}
