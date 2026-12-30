// Paid auxiliary actions, allowing one exterior label imbalance at a time.
#include "../fiftyseven/_exterior.hpp"
// LEGACY_BANKCUT
namespace st {
using namespace exterior;
using namespace std;
struct Slot {
  State s;
  long long mark;
};
struct Signature {
  size_t operator()(const Slot &x) const {
    return Hash()(x.s) + x.mark * 16384139ULL;
  }
};
struct Equal {
  bool operator()(const Slot &a, const Slot &b) const {
    return a.mark == b.mark && Same()(a.s, b.s);
  }
};
static map<int, vector<int>> opens, splits;
static void prepare() {
  for (int j = 1; j <= exterior::N; j++) {
    auto [a, b, u] = types[j];
    if (protect[a] || protect[b])
      continue;
    opens[a].push_back(j);
    splits[u].push_back(-j);
  }
}
template <class F> void branches(const State &s, F use) {
  if (s.k < 16 && s.missing(seq[s.k])) {
    auto t = seq[s.k];
    auto good = [&](int a) {
      return a != t.a && (t.n == 1 || a != t.b) && !s.owes(a);
    };
    for (int j = 0; j < s.n; j++) {
      int a = s.v[j];
      if (!good(a))
        continue;
      for (int i : opens[a]) {
        auto [x, y, z] = types[i];
        if (s.has(y) && good(y) && !s.blocked(z, a, y))
          use(i);
      }
    }
  }
  for (int j = s.n; j < s.n + s.m; j++) {
    int u = s.v[j];
    if ((j > s.n && s.v[j - 1] == u) || !s.has(u))
      continue;
    for (int i : splits[u]) {
      auto [a, b, z] = types[-i];
      if (!s.blocked(a, u) && !s.blocked(b, u))
        use(i);
    }
  }
}
static void act(State &s, int i) {
  auto [a, b, u] = types[abs(i)];
  if (i > 0) {
    s.act({2, a, b, u});
    s.open(u);
  } else {
    s.close(u);
    s.act({1, u, a, b});
  }
  s.step();
}
// Second debt openings in a strict one-pair prefix, including all
// live values supplied by the fixed calendar. Test which openings
// literally reverse without a forced advance at this state.
using Letter = tuple<int, int, int>;
using Couple = pair<int, int>;
static void before_cut(ledger::Tape &g, const deque<Slot> &V) {
  vector<int> dist(g.n, -1), back(g.n, -1);
  vector<int> bfs, source(g.n, -1), parent(g.n, -1);
  map<int, int> single;
  map<Couple, vector<int>> paths;
  dist[0] = 0;
  vector<vector<int>> undo(g.n);
  for (int j = 0; j < g.n; j++) {
    assert(dist[j] >= 0);
    for (int k : g.edges[0][j]) {
      auto e = g.E[k];
      if (dist[e.b] < 0)
        dist[e.b] = dist[j] + 1;
      for (int l : g.edges[0][e.b]) {
        auto h = g.E[l];
        if (h.b == j && e.t == -h.t)
          undo[j].push_back(k);
      }
    }
  }
  int n;
  assert(cin >> n);
  assert(n == 130);
  int pos = 0;
  for (int j = 0; j < n; j++) {
    if (j && back[pos] < 0) {
      bfs.push_back(pos);
      back[pos] = 0;
      source[pos] = j;
    }
    int r;
    cin >> r;
    assert(abs(r) <= OLD);
    int q = -1;
    for (int k : g.edges[0][pos])
      if (g.E[k].t == r)
        q = g.E[k].b;
    assert(q >= 0);
    pos = q;
  }
  assert(pos == g.finish);
  for (int j = 0; j < (int)bfs.size(); j++) {
    int a = bfs[j];
    for (int k : undo[a]) {
      int v = g.E[k].b;
      if (back[v] < 0) {
        bfs.push_back(v);
        back[v] = back[a] + 1;
        parent[v] = k;
        source[v] = source[a];
      }
    }
  }
  map<Couple, pair<int, int>> two;
  set<int> firstout, posted;
  int same = 0, all = 0;
  for (int j = 1; j < g.n; j++) {
    auto &s = V[j].s;
    int x = 0;
    for (int r = s.n; r < s.n + s.m; r++) {
      int v = s.v[r];
      if (!old[v]) {
        if (x)
          ++same;
        assert(!x || x == v);
        x = v;
      }
    }
    if (!x)
      continue;
    firstout.insert(x);
    if (back[j] >= 0) {
      posted.insert(x);
      if (!single.count(x) || single.at(x) > back[j])
        single[x] = back[j];
    }
    if (s.k == 16 || !s.missing(seq[s.k]))
      continue;
    auto t = seq[s.k];
    vector<int> good;
    for (int k = 0; k < s.n; k++) {
      int a = s.v[k];
      if (protect[a] || s.owes(a) || a == t.a || (t.n == 2 && a == t.b))
        continue;
      for (int b : good) {
        int u = join(a, b);
        if (u <= 0 || old[u] || s.blocked(u, a, b))
          continue;
        all++;
        auto [w, _] =
            two.emplace(Couple{x, u}, pair<int, int>{1000000, 1000000});
        w->second.first = min(w->second.first, dist[j] + 1);
        if (back[j] < 0)
          continue;
        State q = s;
        q.act({2, a, b, u});
        q.open(u);
        q.step();
        if (q.k != s.k)
          continue;
        q.close(u);
        q.act({1, u, a, b});
        q.step();
        assert(Same()(s, q));
        if (w->second.second > back[j] + 1) {
          w->second.second = back[j] + 1;
          vector<int> path{source[j], a, b};
          for (int z = j; parent[z] >= 0; z = g.E[parent[z]].a)
            path.push_back(g.E[parent[z]].t);
          reverse(path.begin() + 3, path.end());
          paths[{x, u}] = path;
        }
      }
      good.push_back(a);
    }
  }
  cout << "physical " << firstout.size() << " " << posted.size() << " " << all
       << " " << same << " " << bfs.size() << "\n";
  for (auto [v, t] : single)
    cout << "solo " << v << " " << t << "\n";
  for (auto &[p, path] : paths) {
    cout << "walk " << p.first << " " << p.second;
    for (int i : path)
      cout << " " << i;
    cout << "\n";
  }
  for (auto [k, z] : two)
    cout << "double " << k.first << " " << k.second << " " << z.first << " "
         << (z.second == 1000000 ? -1 : z.second) << "\n";
}
static void solve(bool coupled) {
  fill(begin(ledger::z), end(ledger::z), 0);
  ledger::Tape g;
  g.start = 0;
  g.E = {{0, 1, codes.at(key(min(loan.a, loan.b), max(loan.a, loan.b)))}};
  deque<Slot> V{{}, {first, 0}};
  unordered_map<Slot, int, Signature, Equal> ids{{V[1], 1}};
  for (int j = 1; j < int(V.size()); j++) {
    auto t = V[j];
    if (V.size() >= 500000) {
      cout << "ceiling " << j << " " << V.size() << " " << g.E.size() << endl;
      return;
    }
    branches(t.s, [&](int i) {
      if (abs(i) > OLD && t.mark) {
        if (coupled ? (newvalue[abs(i)] != t.mark % MAXT)
                    : (abs(i) != abs(t.mark) % 1024))
          return;
      }
      auto v = t;
      act(v.s, i);
      if (abs(i) > OLD && coupled) {
        // Result count is the physical debt in this exterior result.
        // Argument count can have either sign. No pairing hypothesis.
        int x = newvalue[abs(i)];
        int r = t.mark ? t.mark / MAXT / 128 : 0;
        int a = t.mark ? (t.mark / MAXT) % 128 - 64 : 0;
        int d = i > 0 ? 1 : -1;
        if (types[abs(i)].u == x)
          r += d;
        else
          a += d;
        assert(r >= 0 && r < 64 && a >= -64 && a < 64);
        assert(r == count(v.s.v + v.s.n, v.s.v + v.s.n + v.s.m, x));
        v.mark = (r || a) ? x + 1LL * MAXT * (r * 128 + a + 64) : 0;
      } else if (abs(i) > OLD) {
        int m = t.mark;
        if (!m)
          v.mark = i;
        else if ((m > 0) == (i > 0))
          v.mark = m + (i > 0 ? 1024 : -1024);
        else if (abs(m) >= 1024)
          v.mark = m + (i > 0 ? 1024 : -1024);
        else
          v.mark = 0;
      }
      auto [it, ok] = ids.emplace(v, V.size());
      if (ok)
        V.push_back(v);
      g.E.push_back({j, it->second, i});
    });
  }
  g.n = int(V.size());
  g.finish = ids.at({goal, 0});
  cout << "graph " << g.n << " " << g.E.size() << " " << g.finish << endl;
  g.build();
  before_cut(g, V);
  unit = 1;
  depth = 64;
  if (!g.cut(2 * depth, 2 * depth, false))
    return;
  unit = 2;
  for (int i = 1; i <= exterior::N; i++) {
    ledger::z[ledger::N + i] = exterior::tariff[i];
    ledger::z[ledger::N - i] = -exterior::tariff[i];
  }
  for (auto [i, u] : vector<pair<int, int>>{{142, -5}, {259, -8}}) {
    ledger::z[ledger::N + i] = u;
    ledger::z[ledger::N - i] = -u;
  }
  budget = unit * 2 * depth;
  if (!g.cut(budget, 2 * depth, false))
    return;
  for (int j = 1; j <= exterior::N; j++) {
    R x = j * R(0x9e3779b97f4a7c15ull);
    for (int k = 0; k < 4; k++)
      x = (x ^ (x >> 31)) * R(0xbf58476d1ce4e5b9ull);
    residue[j] = x;
  }
  stop = 3000000;
  test(g, 70);
}
} // namespace st
int main() {
  exterior::read();
  st::prepare();
  st::solve(false);
  cout << "coupled" << endl;
  st::solve(true);
}
