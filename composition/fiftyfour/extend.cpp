// Reuse the LIII physical suffix construction. Rebuild the map for the replay.
#include <chrono>
#include <numeric>

// At most one first successor is excluded by an incoming arc.
// Retain the cheapest two suffixes with distinct first successors.
#define main saved_main
#include "../twentyeight/exchange.cpp"
#undef main
struct Path {
  int next, tail, cost;
};
#ifdef MEASURE_ARRIVALS
#include "_activated.hpp"
#else
#include "_gradual.hpp"
#endif
int main() {
  int m, r, t, n, d, b, lo;
  while (cin >> m >> r >> t >> n >> d >> b >> lo) {
    vector<array<int, 4>> table(m);
    for (auto &a : table)
      for (int &x : a)
        cin >> x;
    Adj g(N);
    for (int i = 0, u, v, c, l; i < n; i++) {
      cin >> u >> v >> c >> l;
      g[u].push_back({v, c, l});
    }
    Solver s(r, t, table, g);
    int np;
    cin >> np;
    vector<array<int, 8>> entries(np);
    assert(lo == 6 && np == 18750);
    vector<array<int, 5>> parent(np / 5);
    vector<int> fees(np), before(np), best(np, b + 1);
    for (int a = 0; a < np; a++) {
      int i = r;
      for (int k = 0; k < 8; k++)
        entries[a][k] = k;
      for (int l = 0; l < lo; l++) {
        int j;
        cin >> j;
        if (l < 5) {
          if (a % 5 == 0)
            parent[a / 5][l] = j;
          else
            assert(parent[a / 5][l] == j);
        }
        before[a] = i % N;
        auto it = find_if(s.arcs[i].begin(), s.arcs[i].end(),
                          [&](Edge E) { return E.dst % N == j; });
        if (it == s.arcs[i].end()) {
          fees[a] = 100000;
          continue;
        }
        fees[a] += it->cost;
        for (int &k : entries[a])
          k = s.next[k][it->letter];
        i = it->dst;
      }
      for (int &k : entries[a])
        k += i * s.n;
    }
#ifdef MEASURE_ARRIVALS
    constexpr int passes = 1;
    Activated groups[2];
    Arrival gate;
    gate.make(s);
#else
    constexpr int passes = 2;
    Batch groups[2];
#endif
    for (int a = 0; a < np; a++)
      groups[a % 5 != 0].order.push_back(a);
    for (auto &group : groups)
#ifdef MEASURE_ARRIVALS
      group.make(gate);
#else
      group.make(entries);
#endif
    int length = -1;
    vector<vector<int>> witnesses;
    for (int pass = 0; pass < passes; pass++) {
      fill(best.begin(), best.end(), b + 1);
      vector<Path> pool = {{-1, 0, b + 1}, {-1, 0, 0}};
      unordered_map<int, array<int, 2>> D;
      vector<pair<int, int>> layer;
      for (int k = 0; k < s.n; k++)
        if (s.delta[k]) {
          int v = (r + N) * s.n + k;
          D[v] = {1, 0};
          layer.emplace_back(v, 1);
        }
      int rounds = 0;
      for (int step = lo; step <= d && !layer.empty(); step++) {
        vector<int> ref(np);
        for (auto &group : groups)
          group.run(20 * pass + rounds, ref, entries, best, before, fees, D,
                    pool, rounds < 20);
        if (rounds < 20) {
          if (pass)
            assert(witnesses[rounds] == ref);
          else
            witnesses.push_back(ref);
        }
        rounds++;
        for (int index = 0; index < np; index++) {
          int a = index;
          int start = ref[a];
          if (start)
            best[a] = fees[a] + pool[start].cost;
          if (start && !pass) {
            cout << a << " " << step << " " << best[a] << " ";
            int len = lo;
            for (int q = start; q != 1; q = pool[q].tail) {
              cout << pool[q].next << " ";
              len++;
            }
            assert(len == step);
          }
        }
        if (step == d || (pass && rounds == 20))
          break;
        vector<pair<int, int>> fresh;
        for (auto [i, q] : layer) {
          int node = i / s.n;
          for (auto a : s.in[node]) {
            if (a.dst % N == pool[q].next)
              continue;
            int v = a.dst * s.n + s.prev[i % s.n][a.letter],
                w = pool[q].cost + a.cost;
            if (w + s.potential(v) > b)
              continue;
            auto &row = D[v];
            int pos = pool[row[0]].next == node % N ? 0 : 1;
            if (pool[row[pos]].cost <= w)
              continue;
            int u = pool.size();
            pool.push_back({node % N, q, w});
            row[pos] = u;
            if (pool[row[0]].cost > pool[row[1]].cost)
              swap(row[0], row[1]);
            fresh.emplace_back(v, u);
          }
        }
        layer.clear();
        for (auto [v, q] : fresh)
          if (D[v][0] == q || D[v][1] == q)
            layer.emplace_back(v, q);
      }
      assert(rounds >= 20);
      if (!pass)
        length = rounds;
      else
        assert(rounds == 20);
    }
    for (auto &group : groups)
      group.audit(entries);
    cout << " " << length;
#ifdef MEASURE_ARRIVALS
    gate.show();
#endif
    for (auto &g : groups)
      g.show();
    cout << endl;
  }
}
