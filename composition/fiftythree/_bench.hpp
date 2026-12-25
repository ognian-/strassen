// Compare preannounced horizons. The benchmark holds the separate alternatives
// together to verify every read. Each deployment releases its pilot storage.
using Clock = chrono::steady_clock;
using ns = long long;
using Eight = array<int, 8>;
using Two = array<int, 2>;
static ns elapsed(Clock::time_point t) {
  return chrono::duration_cast<chrono::nanoseconds>(Clock::now() - t).count();
}
struct Cache {
  int limit = 0, peak = 0, slots = 0, duplicates = 0;
  vector<Eight> ids;
  vector<Two> keep;
  vector<int> stamp;
  ns setup = 0;
  ns bill[3] = {};
  void make(const vector<Eight> &entries, const vector<int> &order, int cap) {
    auto t = Clock::now();
    limit = min(int(order.size()), cap / 128);
    ids.resize(limit);
    for (auto &a : ids)
      a.fill(-1);
    {
      vector<Two> keys;
      keys.reserve(8 * limit);
      for (int a = 0; a < limit; a++)
        for (int k = 0; k < 8; k++)
          keys.push_back({entries[order[a]][k], 8 * a + k});
      peak =
          int(keys.capacity() * sizeof(Two) + ids.capacity() * sizeof(Eight));
      sort(keys.begin(), keys.end());
      for (int i = 0, j; i < int(keys.size()); i = j) {
        j = i + 1;
        while (j < int(keys.size()) && keys[i][0] == keys[j][0])
          j++;
        if (j == i + 1)
          continue;
        duplicates += j - i - 1;
        for (int h = i; h < j; h++) {
          int p = keys[h][1];
          ids[p / 8][p % 8] = slots;
        }
        slots++;
      }
    }
    keep.resize(slots);
    stamp.assign(slots, -1);
    peak = max(peak, int(ids.capacity() * sizeof(Eight) +
                         keep.capacity() * sizeof(Two) +
                         stamp.capacity() * sizeof(int)));
    assert(peak <= cap);
    setup = elapsed(t);
  }
  void show() {
    cout << " " << limit << " " << peak << " " << slots << " " << duplicates
         << " " << setup;
    for (ns u : bill)
      cout << " " << u;
  }
};

struct Batch {
  vector<int> order;
  Cache cache[3];
  ns full[3] = {}, shorter = 0, checks[3] = {};
  int pos = 0;
  void make(const vector<Eight> &entries) {
    for (int cap : {32768, 262144, 1048576})
      cache[pos++].make(entries, order, cap);
  }
  void run(int round, vector<int> &ref, const vector<Eight> &entries,
           const vector<int> &best, const vector<int> &before,
           const vector<int> &fees, const unordered_map<int, Two> &D,
           const vector<Path> &pool) {
    int tier = round < 2 ? 0 : round < 12 ? 1 : round < 20 ? 2 : -1;
    ns count = -1;
    auto scan = [&](Cache *c, int n, bool write) {
      auto t = Clock::now();
      ns used = 0, hits = 0;
      for (int j = 0; j < n; j++) {
        int a = order[j];
        int found = 0, fee = best[a];
        for (int k = 0; k < 8; k++) {
          int id = c && j < c->limit ? c->ids[j][k] : -1;
          Two options{};
          if (id >= 0 && c->stamp[id] == round) {
            options = c->keep[id];
            hits++;
          } else {
            auto it = D.find(entries[a][k]);
            if (it != D.end())
              options = it->second;
            if (id >= 0) {
              c->stamp[id] = round;
              c->keep[id] = options;
            }
          }
          for (int p : options)
            if (p) {
              used++;
              if (pool[p].next != before[a] && fees[a] + pool[p].cost < fee) {
                found = p;
                fee = fees[a] + pool[p].cost;
              }
            }
        }
        if (write)
          ref[a] = found;
        else
          assert(ref[a] == found);
      }
      ns dt = elapsed(t);
      if (c)
        assert(hits == c->duplicates);
      if (n == int(order.size())) {
        if (count < 0)
          count = used;
        assert(count == used);
        if (tier >= 0)
          for (int w = tier; w < 3; w++)
            (c ? c->bill[w] : full[w]) += dt;
      }
      return dt;
    };
    int n = order.size();
    if (tier < 0) {
      scan(nullptr, n, true);
      return;
    }
    // Alternate which method supplies the reference. Exchange the caps too.
    Cache *v[3] = {nullptr, &cache[1], &cache[2]};
    for (int i = 0; i < 3; i++)
      scan(v[(round + i) % 3], n, i == 0);
    for (int w = tier; w < 3; w++)
      checks[w] += count;
    if (round < 2) {
      Cache &c = cache[0];
      if (round == 0)
        shorter += scan(nullptr, c.limit, false);
      c.bill[0] += scan(&c, c.limit, false);
      if (round == 1)
        shorter += scan(nullptr, c.limit, false);
    }
  }
  void show() {
    cout << " " << order.size() << " " << shorter;
    for (ns u : full)
      cout << " " << u;
    for (ns u : checks)
      cout << " " << u;
    for (auto &c : cache)
      c.show();
  }
};
