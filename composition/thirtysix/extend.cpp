#include <map>
#define main saved_main
#include "../twentyeight/exchange.cpp"
#undef main
// Min-plus relaxation from all accepting components. A shorter suffix
// of equal or smaller cost dominates at every incoming two-edge prefix.
struct Link {
  int id, next;
};
int main() {
  int m, r, t, n, d, b, lo;
  while (cin >> m >> r >> t >> n >> d >> b >> lo) {
    vector<array<int, 4>> table(m);
    for (auto &a : table)
      for (auto &j : a)
        cin >> j;
    Adj g(N);
    for (int i = 0; i < n; ++i) {
      int u, v, c, l;
      cin >> u >> v >> c >> l;
      g[u].push_back({v, c, l});
    }
    Solver s(r, t, table, g);
    vector<int> idx(s.distance.size(), -1);
    vector<Link> arena;
    vector<int> layer;
    for (int k = 0; k < s.n; k++)
      if (s.delta[k]) {
        int v = (r + N) * s.n + k;
        layer.push_back(v);
        idx[v] = arena.size();
        arena.push_back({v, -1});
      }
    int np;
    cin >> np;
    vector<array<int, 8>> entries(np);
    vector<int> fees(np), best(np, b + 1);
    for (int a = 0; a < np; a++) {
      int i = r;
      for (int k = 0; k < 8; k++)
        entries[a][k] = k;
      for (int l = 0; l < lo; l++) {
        int j;
        cin >> j;
        auto it = find_if(s.arcs[i].begin(), s.arcs[i].end(),
                          [&](Edge E) { return E.dst % N == j; });
        if (it == s.arcs[i].end()) {
          fees[a] = 100000;
          continue;
        }
        fees[a] += it->cost;
        for (auto &k : entries[a])
          k = s.next[k][it->letter];
        i = it->dst;
      }
      for (auto &k : entries[a])
        k += i * s.n;
    }
    for (int step = lo; step <= d && !layer.empty(); step++) {
      for (int a = 0; a < np; a++) {
        int start = -1;
        for (int v : entries[a])
          if (fees[a] + s.distance[v] < best[a]) {
            best[a] = fees[a] + s.distance[v];
            start = idx[v];
          }
        if (start >= 0) {
          cout << a << " " << step << " " << best[a] << " ";
          int length = lo;
          for (int i = arena[start].next; i >= 0; i = arena[i].next) {
            cout << (arena[i].id / s.n) % N << " ";
            length++;
          }
          assert(length == step);
        }
      }
      if (step == d)
        break;
      // Keep the entire old layer immutable until the next is complete.
      vector<int> fresh;
      int mark = arena.size();
      vector<array<int, 3>> snap;
      for (int i : layer)
        snap.push_back({i, s.distance[i], idx[i]});
      for (auto [i, c, q] : snap)
        for (auto a : s.in[i / s.n]) {
          int v = a.dst * s.n + s.prev[i % s.n][a.letter];
          int w = c + a.cost;
          if (w >= s.distance[v] || w + s.potential(v) > b)
            continue;
          if (idx[v] < mark) {
            fresh.push_back(v);
            idx[v] = arena.size();
            arena.push_back({v, q});
          } else
            arena[idx[v]].next = q;
          s.distance[v] = w;
        }
      layer.swap(fresh);
    }
    cout << endl;
  }
}
