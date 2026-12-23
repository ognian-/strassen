#include <chrono>
// At most one first successor is excluded by an incoming arc.
// Retain the cheapest two suffixes with distinct first successors.
#define main saved_main
#include "../twentyeight/exchange.cpp"
#undef main
struct Path {
  int next, tail, cost;
};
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
    vector<int> fees(np), before(np), best(np, b + 1);
    for (int a = 0; a < np; a++) {
      int i = r;
      for (int k = 0; k < 8; k++)
        entries[a][k] = k;
      for (int l = 0; l < lo; l++) {
        int j;
        cin >> j;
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
    vector<Path> pool = {{-1, 0, b + 1}, {-1, 0, 0}};
    unordered_map<int, array<int, 2>> D;
    vector<pair<int, int>> layer;
    for (int k = 0; k < s.n; k++)
      if (s.delta[k]) {
        int v = (r + N) * s.n + k;
        D[v] = {1, 0};
        layer.emplace_back(v, 1);
      }
    using Clock=chrono::steady_clock;
    long long direct_ns=0, cache_ns=0, checked=0,fast_checked=0, reads=0, hits=0;
    auto init=Clock::now();
    unordered_map<int,int> counts;
    for (auto &row:entries) for (int v:row) ++counts[v];
    vector<array<int,8>> ids(np);
    int slots=0;
    for(auto &[v,c]:counts) c=c>1 ? slots++ : -1;
    for(int a=0;a<np;a++)for(int k=0;k<8;k++)ids[a][k]=counts[entries[a][k]];
    vector<array<int,2>> keep(slots);
    vector<int> stamp(slots,-1);
    auto setup=chrono::duration_cast<chrono::nanoseconds>(Clock::now()-init).count();
    for (int step = lo; step <= d && !layer.empty(); step++) {
      vector<int> ref(np);
      auto scan=[&](bool cached){
        auto begin=Clock::now();
        for(int a=0;a<np;a++){
          int found=0,fee=best[a];
          for(int k=0;k<8;k++){
            int v=entries[a][k];
            int id=cached ? ids[a][k] : -1;
            array<int,2> options{};
            if(id>=0 && stamp[id]==step) {options=keep[id]; hits++;}
            else {
              auto it=D.find(v);
              if(it!=D.end()) options=it->second;
              if(id>=0){keep[id]=options;stamp[id]=step;}
              if(cached)reads++;
            }
            for(int q:options) if(q){
              if(cached)fast_checked++;else checked++;
              if(pool[q].next!=before[a] && fees[a]+pool[q].cost<fee){
                found=q;fee=fees[a]+pool[q].cost;
              }
            }
          }
          if(cached) assert(found==ref[a]); else ref[a]=found;
        }
        return chrono::duration_cast<chrono::nanoseconds>(Clock::now()-begin).count();
      };
      direct_ns+=scan(false);
      cache_ns+=scan(true);
      for(int a=0;a<np;a++){
        int start=ref[a];
        if(start)best[a]=fees[a]+pool[start].cost;
        if (start) {
          cout << a << " " << step << " " << best[a] << " ";
          int len = lo;
          for (int q = start; q != 1; q = pool[q].tail) {
            cout << pool[q].next << " ";
            len++;
          }
          assert(len == step);
        }
      }
      if (step == d)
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
    size_t pairs = 0;
    for (auto &[v, row] : D)
      pairs += bool(row[1]);
    cout << " " << D.size() << " " << pool.size() << " "
         << slots << " " << reads << " " << hits << " " << checked << " " << fast_checked << " " << setup << " " << direct_ns << " " << cache_ns;
    cout << endl;
  }
}
