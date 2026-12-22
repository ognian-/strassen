// Distances to one terminal label, followed by exact cancellation tests
// on every cost-viable prefix. Transition charges are positive integers.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <queue>
#include <tuple>
#include <unordered_map>
#include <vector>
using namespace std;
namespace {
using Count = __uint128_t;
constexpr int N = 429;
struct Edge {
  int dst, cost, letter;
};
using Adj = vector<vector<Edge>>;
string decimal(Count q) {
  if (q < 10)
    return string(1, '0' + int(q));
  return decimal(q / 10) + decimal(q % 10);
}
using Names = array<unsigned short, 8>;
struct Key {
  Names live;
  int u, b;
  bool operator==(const Key &q) const {
    return u == q.u && b == q.b && live == q.live;
  }
};
struct Hash {
  size_t operator()(const Key &k) const {
    size_t z = k.u * 65536 + k.b;
    for (auto q : k.live)
      z = (z + q) * 0x9e3779b97f4a7c15ull;
    return z ^ (z >> 27);
  }
};
struct Solver {
  int n, root, goal;
  vector<int> delta;
  vector<array<int, 4>> next, prev;
  Adj arcs, in;
  vector<vector<int>> queue;
  vector<vector<int>> floor;
  vector<int> depth;
  vector<unsigned short> distance;
  int updates = 0, expanded = 0, serial = 0;
  unordered_map<Key, Count, Hash> memo;
  Solver(int r, int t, const vector<array<int, 4>> &table, const Adj &g)
      : root(r), goal(t), arcs(2 * N), in(2 * N) {
    n = 8 * int(table.size());
    delta.resize(n);
    next.resize(n);
    prev.resize(n);
    for (auto &v : prev)
      v.fill(-1);
    const int letters[] = {1, -1, 2, -2};
    for (int k = 0; k < int(table.size()); k++)
      for (int l = 1; l < 9; l++) {
        int id = 8 * k + l - 1;
        delta[id] = table[k][0];
        int x = l / 3, y = l % 3;
        for (int p = 0; p < 4; p++) {
          int d = letters[p], u = x, v = y, z;
          if (abs(d) == 1) {
            u = (6 + x - d * y) % 3;
            z = table[k][1 + y];
          } else {
            v = (6 + y - d / 2 * x) % 3;
            z = table[k][1 + x];
          }
          int j = 8 * z + 3 * u + v - 1;
          assert(0 <= j && j < n && prev[j][p] == -1);
          next[id][p] = j;
          prev[j][p] = id;
        }
      }
    for (int i = 0; i < 2 * N; i++) {
      if (i == root + N || i == goal)
        continue;
      for (auto e : g[i % N]) {
        int j = e.dst;
        if (i >= N || j == goal)
          j += N;
        if (j == root)
          continue;
        arcs[i].push_back({j, e.cost, e.letter});
        in[j].push_back({i, e.cost, e.letter});
      }
    }
    // Lower bound on travel to this block. A prefix reaching its
    // character block needs at least the free block distance in moves.
    depth.assign(n / 8, -1);
    vector<int> bfs{0};
    depth[0] = 0;
    for (int i = 0; i < int(bfs.size()); i++)
      for (int l = 1; l < 4; l++) {
        int k = bfs[i], p = table[k][l];
        if (depth[p] < 0) {
          bfs.push_back(p);
          depth[p] = depth[k] + 1;
        }
      }
    assert(int(bfs.size()) == n / 8);
    floor.assign(*max_element(depth.begin(), depth.end()) + 1,
                 vector<int>(N * 2, 65535));
    floor[0][root] = 0;
    priority_queue<pair<int, int>> q;
    q.push({0, root});
    while (!q.empty()) {
      auto [neg, u] = q.top();
      q.pop();
      if (floor[0][u] != -neg)
        continue;
      for (auto e : arcs[u])
        if (e.cost - neg < floor[0][e.dst]) {
          floor[0][e.dst] = e.cost - neg;
          q.push({neg - e.cost, e.dst});
        }
    }
    for (int k = 1; k < int(floor.size()); k++)
      for (int u = 0; u < N * 2; u++)
        for (auto e : arcs[u])
          floor[k][e.dst] = min(floor[k][e.dst], e.cost + floor[k - 1][u]);
    distance.assign(n * 2 * N, 65535);
    for (int i = 0; i < n; i++)
      if (delta[i])
        relax((root + N) * n + i, 0);
  }
  int potential(int state) { return floor[depth[(state % n) / 8]][state / n]; }
  void relax(int state, int val) {
    if (distance[state] <= val)
      return;
    int total = val + potential(state);
    if (total >= 65535)
      return;
    ++updates;
    distance[state] = val;
    if (total >= int(queue.size()))
      queue.resize(total + 1);
    queue[total].push_back(state);
  }
  int origin() const {
    return *min_element(distance.begin() + root * n,
                        distance.begin() + root * n + 8);
  }
  int available(int stop) {
    while (serial < int(queue.size())) {
      if ((stop >= 0 && serial > stop) || (stop < 0 && serial > origin()))
        break;
      for (int pos = 0; pos < int(queue[serial].size()); pos++) {
        int q = queue[serial][pos];
        if (distance[q] + potential(q) != serial)
          continue;
        ++expanded;
        int u = q / n, k = q % n;
        for (auto e : in[u])
          relax(e.dst * n + prev[k][e.letter], distance[q] + e.cost);
      }
      queue[serial].clear();
      serial++;
    }
    return origin();
  }
  // Keep every label that can still contribute at or below b. If the
  // whole first layer cancels, the least discarded bound is safe to try.
  Names viable(Edge e, int b, const Names &live) {
    Names active{};
    int p = 0;
    for (int k : live) {
      if (!k)
        break;
      int y = next[k - 1][e.letter];
      if (int(distance[e.dst * n + y]) + e.cost <= b)
        active[p++] = y + 1;
    }
    for (int i = 1; i < p; i++) {
      for (int j = i; j > 0 && active[j] < active[j - 1]; j--)
        swap(active[j], active[j - 1]);
    }
    return active;
  }
  Count explore(int u, int b, const Names &live, bool sum) {
    if (u == root + N) {
      int z = 0;
      for (int k : live)
        if (k)
          z += delta[k - 1];
      return !sum || z;
    }
    Key key = {live, u, b};
    auto p = memo.find(key);
    if (p != memo.end())
      return p->second;
    Count ans = 0;
    for (auto e : arcs[u]) {
      Names active = viable(e, b, live);
      if (!active[0])
        continue;
      Count q = explore(e.dst, b - e.cost, active, sum);
      assert(ans + q >= ans);
      ans += q;
    }
    memo.emplace(key, ans);
    return ans;
  }
  vector<int> show(int u, int b, const Names &live, bool sum) {
    if (u == root + N)
      return {root};
    for (auto e : arcs[u]) {
      auto a = viable(e, b, live);
      if (a[0] && explore(e.dst, b - e.cost, a, sum)) {
        auto w = show(e.dst, b - e.cost, a, sum);
        w.insert(w.begin(), u % N);
        return w;
      }
    }
    abort();
  }
  void solve() {
    int first = available(-1);
    if (first == 65535) {
      cout << " -1 " << expanded << "\n";
      return;
    }
    cout << " " << first;
    int b = first;
    bool uniform = *max_element(delta.begin(), delta.end()) == 0 ||
                   *min_element(delta.begin(), delta.end()) == 0;
    for (bool sum : {false, true}) {
      int rounds = 0;
      for (;;) {
        ++rounds;
        if (sum && b > first)
          available(b);
        Names live{};
        int l = 0;
        for (int i = 0; i < 8; i++)
          if (distance[root * n + i] <= b)
            live[l++] = i + 1;
        if (!sum || !uniform)
          memo.clear();
        auto v = explore(root, b, live, sum);
        if (v) {
          auto path = show(root, b, live, sum);
          cout << " " << b << " " << rounds << " " << decimal(v) << " "
               << memo.size() << " " << path.size();
          for (int i : path)
            cout << " " << i;
          break;
        }
        // Unsettled distance entries have lower bound serial. Never skip
        // a possible new label at the initial vertex.
        assert(sum);
        b += 1;
        assert(b < 65535 && rounds < 2048);
      }
    }
    cout << " " << expanded << " " << updates << "\n";
  }
};
} // namespace
int main() {
  int nt;
  cin >> nt;
  while (nt--) {
    int m, count;
    cin >> m >> count;
    vector<array<int, 4>> table(m);
    for (auto &row : table)
      for (int &v : row)
        cin >> v;
    while (count--) {
      int root, goal, n;
      cin >> root >> goal >> n;
      vector<array<int, 6>> raw(n);
      for (auto &row : raw)
        for (int &v : row)
          cin >> v;
      for (int mode = 0; mode < 3; mode++) {
        Adj g(N);
        for (auto [i, j, letter, loaded, mix, fee] : raw) {
          assert(fee == 1 + mix + loaded);
          g[i].push_back(
              {j, mode == 0 ? fee : (mode == 1 ? 1 : loaded), letter});
        }
        Solver solver(root, goal, table, g);
        solver.solve();
      }
      cout.flush();
    }
  }
  return 0;
}
