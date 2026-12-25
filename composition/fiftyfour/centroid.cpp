// Terminal-centroid audit. No fitted cutoff and no access to the prefix chart.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <sys/resource.h>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
namespace {
using P = uint32_t;
using List = vector<int>;
using Tot = long long;
constexpr int inf = 100000;
struct Answer {
  int cost = inf;
  Tot ties = 0;
  void add(int v, Tot n) {
    if (v < cost)
      cost = v, ties = 0;
    if (v == cost)
      ties += n;
  }
  bool operator==(const Answer &) const = default;
};
struct Cell {
  int mask;
  P x;
  Answer a;
  vector<pair<int, int>> ways;
};
struct Score {
  P x;
  int cost;
  P hits = 0;
};
struct Candidate {
  int m;
  Tot visits, sample, estimate;
  Answer a;
};
struct Rights {
  P I, V;
  unordered_map<P, Answer> fixed, project;
  map<string, P> normalized;
  unordered_map<P, int> use;
  int last;
  map<pair<int, Tot>, pair<P, vector<int>>> cheapest;
};
struct Entry {
  Answer a;
  vector<int> support;
};
struct Chart {
  int n, w, whole, ua;
  P low, universe;
  vector<Cell> pool;
  vector<List> index;
  vector<vector<Score>> raw;
  vector<int> scratch;
  vector<array<int, 3>> winners;
  vector<array<int, 3>> blocks;
  map<string, Tot> stat;
  Answer best, control;
  vector<int> worst, cut, alias;
  Tot quotepeak = 0;
  P flip(P x) const { return ((x & low) << w) | (x >> w); }
  P enc(const string &b) const {
    P x = 0;
    for (int i = 0; i < w; i++) {
      assert(b[i] == '1' || b[i] == '2');
      x |= 1u << (i + (b[i] == '2' ? w : 0));
    }
    return x;
  }
  Score join(P x, P y) const {
    auto c = x & flip(y);
    return {(x | y) & ~(c | flip(c)), popcount(c)};
  }
  // Literal named control uses inclusive sets (both bits set on a tie).
  Score old(P x, P y) const {
    P same = x & y;
    P gap = low & ~(same | (same >> w));
    return {same | ((gap | (gap << w)) & (x | y)), popcount(gap), gap};
  }
  Chart(int leaves, int width)
      : n(leaves), w(width), whole((1 << n) - 1), ua(1 << (n - 1)),
        low((1u << w) - 1), universe((1u << (2 * w)) - 1), index(1 << n),
        raw(1 << n), scratch(1u << (2 * w), -1) {
    assert(n % 2 && n <= 11 && w <= 10);
  }
  void branches() {
    for (int i = 0; i < n; i++) {
      string b;
      cin >> b;
      assert(int(b.size()) == w);
      int m = 1 << i;
      index[m].push_back(pool.size());
      pool.push_back({m, enc(b), {0, 1}, {}});
      raw[m].push_back({enc(b), 0});
    }
    for (int s = 1; s <= whole; s++) {
      if (popcount(unsigned(s)) > n / 2 || has_single_bit(unsigned(s)))
        continue;
      auto &ids = index[s];
      for (int a = (s - 1) & s; a; a = (a - 1) & s) {
        int b = s ^ a;
        if (a > b)
          continue;
        for (auto x : raw[a])
          for (auto y : raw[b]) {
            auto u = old(x.x, y.x);
            raw[s].push_back({u.x, x.cost + y.cost + u.cost,
                              x.hits | y.hits | u.hits |
                                  (((x.hits & y.hits) | (x.hits & u.hits) |
                                    (u.hits & y.hits)) &
                                   low)
                                      << w});
          }
        stat["inside"] += index[a].size() * index[b].size();
        for (auto i : index[a])
          for (auto j : index[b]) {
            auto p = join(pool[i].x, pool[j].x);
            auto &k = scratch[p.x];
            if (k < 0) {
              k = pool.size();
              pool.push_back({s, p.x, {}, {}});
              ids.push_back(k);
            }
            attach(pool[k], i, j, p.cost, true);
          }
      }
      for (auto i : ids) {
        scratch[pool[i].x] = -1;
        stat["stored_edges"] += pool[i].ways.size();
      }
      sort(ids.begin(), ids.end(),
           [&](int i, int j) { return pool[i].x < pool[j].x; });
    }
    stat["inside_profiles"] = pool.size();
  }
  void attach(Cell &c, int i, int j, int d, bool save) {
    const auto &a = pool[i].a, &b = pool[j].a;
    int v = a.cost + b.cost + d;
    if (v < c.a.cost)
      c.ways.clear();
    c.a.add(v, a.ties * b.ties);
    if (save && v == c.a.cost)
      c.ways.emplace_back(i, j);
  }
  void partition() {
    auto order = [](int x, int y) {
      return pair{popcount(unsigned(x)), x} < pair{popcount(unsigned(y)), y};
    };
    for (int a = 1; a < whole; a++) {
      if (index[a].empty())
        continue;
      int t = whole ^ a;
      for (int b = (t - 1) & t; b; b = (b - 1) & t) {
        int c = t ^ b;
        if (a < b && b < c && !index[b].empty() && !index[c].empty()) {
          array<int, 3> m = {a, b, c};
          sort(m.begin(), m.end(), order);
          blocks.push_back(m);
        }
      }
    }
    sort(blocks.begin(), blocks.end(), [](auto u, auto v) {
      return tie(u[2], u[0], u[1]) < tie(v[2], v[0], v[1]);
    });
  }
  void literal() {
    vector<Tot> masks(1 << w);
    auto mark = [this](P x, P y, P hit) {
      return x | y | hit | ((((x & y) | ((x | y) & hit)) & low) << w);
    };
    for (auto [a, b, c] : blocks) {
      stat["volume"] += raw[a].size() * raw[b].size() * raw[c].size();
      for (auto x : raw[a])
        for (auto y : raw[b]) {
          auto u = old(x.x, y.x);
          P f = mark(x.hits, y.hits, u.hits);
          for (auto z : raw[c]) {
            auto v = old(u.x, z.x);
            ++masks[mark(f, z.hits, v.hits) >> w];
            control.add(x.cost + y.cost + z.cost + u.cost + v.cost, 1);
          }
        }
    }
    for (int i = 0; i < 1 << w; i++)
      if (masks[i])
        cout << "floor " << i << " " << masks[i] << "\n";
  }
  Rights rights(int c) {
    P I = universe, U = 0;
    for (auto k : index[c]) {
      P op = flip(pool[k].x);
      I &= op;
      U |= op;
    }
    stat["last_tables"]++;
    stat["setup"] += index[c].size();
    return {I, I ^ U, {}, {}, {}, {}, c, {}};
  }
  void close(const Rights &r) {
    auto n = index[r.last].size();
    stat["cache_misses"] += r.fixed.size();
    stat["response_misses"] += r.project.size();
    stat["signature_misses"] += r.normalized.size();
    stat["cache_quote"] += n * r.fixed.size();
    stat["response_quote"] += n * r.project.size();
    stat["signature_quote"] += n * r.normalized.size();
    for (auto [key, k] : r.use) {
      stat["repeats"] += k > 1;
      stat["largest_reuse"] = max<Tot>(stat["largest_reuse"], k);
    }
    stat["peak_fixed"] = max<Tot>(stat["peak_fixed"], r.fixed.size());
    stat["peak_project"] = max<Tot>(stat["peak_project"], r.project.size());
    stat["peak_quote_support"] =
        max<Tot>(stat["peak_quote_support"], quotepeak);
    stat["tie_writes"] += quotepeak;
    quotepeak = 0;
  }
  Candidate trial(int a, int b, int c, Rights *r) {
    const auto &X = index[a];
    const auto &Y = index[b];
    const auto &Z = index[c];
    int p = X.size() * Y.size();
    vector<Cell> front;
    for (auto i : X)
      for (auto j : Y) {
        auto v = join(pool[i].x, pool[j].x);
        auto &k = scratch[v.x];
        if (k == -1) {
          k = front.size();
          front.push_back({a | b, v.x, {}, {}});
        }
        attach(front[k], i, j, v.cost, r);
      }
    int m = front.size();
    for (auto &u : front)
      scratch[u.x] = -1;
    // A fixed deterministic sample of the same physical pair list.
    int n = min(4, p);
    set<P> sample;
    for (int i = 0; i < n; i++) {
      int id = i * p / n;
      sample.insert(join(pool[X[id / Y.size()]].x, pool[Y[id % Y.size()]].x).x);
    }
    Candidate value{m,
                    p + m * Tot(Z.size()),
                    n,
                    p * (12 + 12 / n * Tot(sample.size()) * Tot(Z.size())),
                    {}};
    unordered_set<P> local;
    Tot active = 0, fan = 0;
    if (r) {
      stat["first"] += p;
      stat["visits"] += m;
      stat["last"] += m * Z.size();
    }
    for (auto &u : front) {
      Answer quote;
      vector<int> support;
      string sig;
      int base = 0;
      for (auto k : Z) {
        auto &v = pool[k];
        int price = v.a.cost + popcount(u.x & flip(v.x));
        if (r) {
          if (sig.empty())
            base = price;
          sig.push_back(char(price - base + 64));
          int normalized =
              popcount((u.x & r->V) & flip(v.x)) + popcount(u.x & r->I);
          assert(normalized + v.a.cost == price);
          if (price < quote.cost)
            support.clear();
          if (price <= quote.cost)
            support.push_back(k);
        }
        quote.add(price, v.a.ties);
      }
      int cost = u.a.cost + quote.cost;
      value.a.add(cost, u.a.ties * quote.ties);
      if (!r)
        continue;
      if (cost < best.cost)
        winners.clear();
      if (cost <= best.cost)
        for (auto [i, j] : u.ways)
          for (int k : support)
            winners.push_back({i, j, k});
      best.add(cost, u.a.ties * quote.ties);
      active += u.ways.size();
      fan += support.size();
      auto s = u.x & r->V;
      auto cq = quote;
      cq.cost -= popcount(u.x & r->I);
      local.insert(s);
      auto [j, fresh] = r->project.emplace(s, cq);
      if (fresh)
        quotepeak += support.size();
      assert(j->second == cq);
      assert(r->fixed.emplace(u.x, quote).first->second == quote);
      r->use[s]++;
      auto [t, insert] = r->normalized.emplace(sig, u.x);
      if (!insert && cut.empty() && (t->second & r->V) != s)
        cut = {a, b, c, int(t->second), int(u.x), int(r->I), int(r->V)};
      auto [f, ins] =
          r->cheapest.try_emplace(pair{quote.cost, quote.ties}, u.x, support);
      if (!ins && f->second.second != support) {
        stat["support_changes"]++;
        if (alias.empty()) {
          int witness = -1;
          for (int k : support)
            if (find(f->second.second.begin(), f->second.second.end(), k) ==
                f->second.second.end())
              witness = k;
          assert(witness >= 0);
          const auto &v = pool[witness];
          auto prev = f->second.first;
          int altered = v.a.cost + popcount(prev & flip(v.x));
          assert(altered > quote.cost);
          alias = {c,        int(prev),  int(u.x),        int(v.x),
                   v.a.cost, quote.cost, int(quote.ties), altered};
        }
      }
    }
    if (r) {
      stat["local_quote"] += local.size() * Z.size();
      stat["local_groups"] += local.size();
      stat["peak_front"] = max<Tot>(stat["peak_front"], m);
      stat["peak_productions"] = max(stat["peak_productions"], active);
      stat["peak_right"] = max(stat["peak_right"], fan);
    }
    return value;
  }
  void orders() {
    int last = 0;
    Rights r{};
    for (auto [a, b, c] : blocks) {
      if (c != last) {
        if (last)
          close(r);
        r = rights(c);
        last = c;
      }
      int A = index[a].size(), B = index[b].size(), C = index[c].size();
      array<Candidate, 3> q = {trial(a, b, c, &r), trial(a, c, b, nullptr),
                               trial(b, c, a, nullptr)};
      assert(q[0].a == q[1].a && q[0].a == q[2].a);
      int width = min({q[0].m, q[1].m, q[2].m});
      Tot cheap = min({q[0].visits, q[1].visits, q[2].visits}), narrow = inf;
      for (auto u : q)
        if (u.m == width)
          narrow = min(narrow, u.visits);
      stat["narrow"] += narrow;
      stat["least"] += cheap;
      stat["narrow_losses"] += narrow > cheap;
      stat["base_losses"] += q[0].visits > cheap;
      int h = C >= max(A, B) ? 0 : B >= A ? 1 : 2;
      stat["heavy"] += q[h].visits;
      stat["heavy_losses"] += q[h].visits > cheap;
      int use = 0;
      if (max({A * B, A * C, B * C}) > 64) {
        for (int k = 0; k < 3; k++) {
          stat["samples"] += q[k].sample;
          if (q[k].estimate < q[use].estimate)
            use = k;
        }
      }
      stat["sampled"] += q[use].visits;
      stat["changes"] += use != 0;
      stat["partitions"]++;
      if (worst.empty() || narrow - cheap > worst[0]) {
        worst = {int(narrow - cheap), a, b, c, A, B, C, q[0].a.cost,
                 int(q[0].a.ties)};
        for (auto &v : q)
          worst.insert(worst.end(), {v.m, int(v.visits)});
      }
    }
    close(r);
    assert(best == control);
    stat["price"] = best.cost;
    stat["names"] = best.ties;
  }
  // Timed cold solves with the same branch chart. Keep tied right ids
  // with each answer. No literal, audit or signature work here.
  void timed(int mode) {
    int last = 0;
    P I = 0, V = 0;
    unordered_map<P, Entry> cache;
    vector<array<int, 3>> choices;
    Answer optimum;
    Tot misses = 0, edges = 0, charged = 0;
    clock_t start = clock();
    for (auto [a, b, c] : blocks) {
      if (last != c) {
        cache.clear();
        if (mode == 2) {
          I = universe;
          V = 0;
          for (int k : index[c]) {
            P op = flip(pool[k].x);
            I &= op;
            V |= op;
          }
          V ^= I;
        } else
          V = universe;
        last = c;
      }
      vector<Cell> front;
      for (auto i : index[a])
        for (auto j : index[b]) {
          auto v = join(pool[i].x, pool[j].x);
          auto &k = scratch[v.x];
          if (k == -1) {
            k = front.size();
            front.push_back({a | b, v.x, {}, {}});
          }
          attach(front[k], i, j, v.cost, true);
        }
      for (auto &u : front) {
        scratch[u.x] = -1;
        auto s = u.x & V;
        Entry tmp;
        auto [e, fresh] = mode ? cache.try_emplace(s) : pair{cache.end(), true};
        auto &q = mode ? e->second : tmp;
        if (fresh) {
          ++misses;
          for (auto k : index[c]) {
            auto &v = pool[k];
            int cost = v.a.cost + popcount(s & flip(v.x));
            ++charged;
            if (cost < q.a.cost)
              q.support.clear();
            if (cost <= q.a.cost)
              q.support.push_back(k);
            q.a.add(cost, v.a.ties);
          }
          edges += q.support.size();
        }
        int cost = u.a.cost + q.a.cost + popcount(u.x & I);
        if (cost < optimum.cost)
          choices.clear();
        if (cost <= optimum.cost)
          for (auto [i, j] : u.ways)
            for (int k : q.support)
              choices.push_back({i, j, k});
        optimum.add(cost, u.a.ties * q.a.ties);
      }
    }
    auto stop = clock();
    assert(choices == winners && optimum == best);
    assert(charged == stat[mode == 2   ? "response_quote"
                           : mode == 1 ? "cache_quote"
                                       : "last"]);
    assert(misses == stat[mode == 2   ? "response_misses"
                          : mode == 1 ? "cache_misses"
                                      : "visits"]);
    if (mode == 2)
      assert(edges == stat["tie_writes"]);
    if (mode == 1)
      stat["literal_writes"] = edges;
    cerr << double(stop - start) / CLOCKS_PER_SEC << " ";
  }
  vector<List> expand(int i) const {
    const auto &u = pool[i];
    if (u.ways.empty())
      return {List{}};
    int m = u.mask & ua ? whole ^ u.mask : u.mask;
    assert(m != whole - ua && m > 0 && !has_single_bit(unsigned(m)));
    vector<List> rows;
    for (auto [a, b] : u.ways)
      for (const auto &x : expand(a))
        for (auto y : expand(b)) {
          y.insert(y.end(), x.begin(), x.end());
          y.push_back(m);
          rows.push_back(move(y));
        }
    assert(rows.size() == size_t(u.a.ties));
    return rows;
  }
  void output() {
    for (auto [k, v] : stat)
      cout << k << " " << v << "\n";
    cout << "worst";
    for (auto h : worst)
      cout << " " << h;
    cout << "\n";
    cout << "normalized";
    for (auto h : cut)
      cout << " " << h;
    cout << "\n";
    cout << "alias";
    for (auto h : alias)
      cout << " " << h;
    cout << "\n";
    set<List> S;
    for (auto [a, b, c] : winners)
      for (const auto &x : expand(a))
        for (const auto &y : expand(b))
          for (auto z : expand(c)) {
            z.insert(z.end(), x.begin(), x.end());
            z.insert(z.end(), y.begin(), y.end());
            sort(z.begin(), z.end());
            assert(int(z.size()) == n - 3 && S.insert(z).second);
          }
    assert(Tot(S.size()) == best.ties);
    for (const auto &v : S) {
      cout << "tree";
      for (auto h : v)
        cout << " " << h;
      cout << "\n";
    }
  }
};
} // namespace
int main() {
  int n, w;
  if (!(cin >> n >> w))
    return 1;
  clock_t start = clock();
  Chart X(n, w);
  X.branches();
  X.partition();
  auto a = clock();
  X.literal();
  auto b = clock();
  X.orders();
  auto c = clock();
  for (int j = 0; j < 3; j++)
    for (int k = 0; k < 3; k++)
      X.timed((j + k) % 3);
  auto emit = clock();
  X.output();
  auto d = clock();
  rusage usage{};
  getrusage(RUSAGE_SELF, &usage);
  cerr << double(a - start) / CLOCKS_PER_SEC << " "
       << double(b - a) / CLOCKS_PER_SEC << " "
       << double(c - b) / CLOCKS_PER_SEC << " "
       << double(d - emit) / CLOCKS_PER_SEC << " " << usage.ru_maxrss << "\n";
}
