#include <chrono>
#include <numeric>
#include <random>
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
    // Change the visit order, then restore original response addresses.
    vector<int> origin(np);
    iota(origin.begin(), origin.end(), 0);
    mt19937 gen(atoi(getenv("LII_SEED")));
    shuffle(origin.begin(), origin.end(), gen);
    auto permute = [&](auto &vec) {
      auto old = vec;
      for (int j = 0; j < np; ++j)
        vec[j] = old[origin[j]];
    };
    permute(entries);
    permute(fees);
    permute(before);
    vector<int> inverse(np);
    for (int j = 0; j < np; ++j)
      inverse[origin[j]] = j;
    vector<Path> pool = {{-1, 0, b + 1}, {-1, 0, 0}};
    unordered_map<int, array<int, 2>> D;
    vector<pair<int, int>> layer;
    for (int k = 0; k < s.n; k++)
      if (s.delta[k]) {
        int v = (r + N) * s.n + k;
        D[v] = {1, 0};
        layer.emplace_back(v, 1);
      }
    using Clock = chrono::steady_clock;
    long long direct_ns = 0, cache_ns = 0, checked = 0, fast_checked = 0,
              reads = 0, hits = 0;
    auto init = Clock::now();
    // Cache payload cap includes the temporary sorted duplicate index.
    const int cap = atoi(getenv("LII_BYTES"));
    int m0 = min(np, 256), repeated = 0;
    {
      vector<int> sample;
      sample.reserve(8 * m0);
      for (int i = 0; i < m0; i++)
        for (int k = 0; k < 8; k++)
          sample.push_back(entries[i][k]);
      sort(sample.begin(), sample.end());
      repeated = sample.end() - unique(sample.begin(), sample.end());
    }
    int limit =
        (repeated >= 2 * m0 || getenv("LII_FORCE")) ? min(np, cap / 128) : 0;
    int peak = m0 * 32, slots = 0;
    vector<array<int, 8>> ids(limit);
    for (auto &row : ids)
      row.fill(-1);
    {
      vector<pair<int, int>> keys;
      keys.reserve(8 * limit);
      for (int a = 0; a < limit; a++)
        for (int k = 0; k < 8; k++)
          keys.emplace_back(entries[a][k], 8 * a + k);
      peak = max(peak, int(keys.capacity() * sizeof(keys[0]) +
                           ids.capacity() * sizeof(ids[0])));
      assert(peak <= cap);
      sort(keys.begin(), keys.end());
      for (int i = 0, j; i < 8 * limit; i = j) {
        j = i + 1;
        while (j < 8 * limit && keys[i].first == keys[j].first)
          ++j;
        if (j > i + 1) {
          for (int k = i; k < j; k++)
            ids[keys[k].second / 8][keys[k].second % 8] = slots;
          ++slots;
        }
      }
    }
    long long revdirect = 0, revcache = 0;
    vector<array<int, 2>> keep(slots);
    vector<int> stamp(slots, -1);
    peak = max(peak, int(ids.capacity() * sizeof(ids[0]) +
                         keep.capacity() * sizeof(keep[0]) +
                         stamp.capacity() * sizeof(int)));
    assert(peak <= cap);
    auto setup =
        chrono::duration_cast<chrono::nanoseconds>(Clock::now() - init).count();
    long long pilotA = 0, pilotB = 0;
    int rounds = 0;
    for (int step = lo; step <= d && !layer.empty(); step++) {
      vector<int> ref(np);
      auto scan = [&](bool cached, bool second) {
        auto begin = Clock::now();
        for (int a = 0; a < np; a++) {
          int found = 0, fee = best[a];
          for (int k = 0; k < 8; k++) {
            int v = entries[a][k];
            int id = cached && a < limit ? ids[a][k] : -1;
            array<int, 2> options{};
            if (id >= 0 && stamp[id] == step) {
              options = keep[id];
              hits++;
            } else {
              auto it = D.find(v);
              if (it != D.end())
                options = it->second;
              if (id >= 0) {
                keep[id] = options;
                stamp[id] = step;
              }
              if (cached)
                reads++;
            }
            for (int q : options)
              if (q) {
                if (cached)
                  fast_checked++;
                else
                  checked++;
                if (pool[q].next != before[a] && fees[a] + pool[q].cost < fee) {
                  found = q;
                  fee = fees[a] + pool[q].cost;
                }
              }
          }
          if (second)
            assert(found == ref[a]);
          else
            ref[a] = found;
        }
        return chrono::duration_cast<chrono::nanoseconds>(Clock::now() - begin)
            .count();
      };
      if ((step - lo) % 2 == 0) {
        direct_ns += scan(false, false);
        cache_ns += scan(true, true);
      } else {
        revcache += scan(true, false);
        revdirect += scan(false, true);
      }
      if (++rounds <= 2) {
        pilotA = direct_ns + revdirect;
        pilotB = cache_ns + revcache;
      }
      for (int index = 0; index < np; index++) {
        int a = inverse[index];
        int start = ref[a];
        if (start)
          best[a] = fees[a] + pool[start].cost;
        if (start) {
          cout << origin[a] << " " << step << " " << best[a] << " ";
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
    cout << " " << D.size() << " " << pool.size() << " " << slots << " "
         << reads << " " << hits << " " << checked << " " << fast_checked << " "
         << setup << " " << direct_ns << " " << cache_ns << " " << peak << " "
         << revdirect << " " << revcache << " " << repeated << " " << limit
         << " " << pilotA << " " << pilotB << " " << rounds;
    cout << endl;
  }
}
