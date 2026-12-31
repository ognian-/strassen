// Directed reachability and reversible components for both original anchors.
#include "../fiftyseven/_bank.hpp"
#include "_signed538.hpp"
using namespace st;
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

struct Linkage {
  vector<int> dist, edge, slot;
  Linkage(int n) : dist(n, -1), edge(n, -1), slot(n, -1) {}
  void visit(const ledger::Tape &g, int rev, vector<int> seeds,
             bool reversible) {
    vector<int> q;
    for (int i = 0; i < int(seeds.size()); ++i)
      if (dist[seeds[i]] < 0) {
        slot[seeds[i]] = i + int(reversible);
        dist[seeds[i]] = 0;
        q.push_back(seeds[i]);
      }
    for (int j = 0; j < int(q.size()); j++) {
      int v = q[j];
      for (int k : g.edges[rev][v]) {
        auto e = g.E[k];
        int u = rev ? e.a : e.b;
        if (dist[u] >= 0)
          continue;
        if (reversible) {
          bool match = false;
          for (int t : g.edges[0][u])
            if (g.E[t].b == v && g.E[t].t == -e.t) {
              match = true;
              break;
            }
          if (!match)
            continue;
        }
        dist[u] = dist[v] + 1;
        slot[u] = slot[v];
        edge[u] = k;
        q.push_back(u);
      }
    }
  }
};
static vector<int> prefix(const ledger::Tape &g, Linkage &l, int v, int rev) {
  vector<int> r;
  while (l.edge[v] >= 0) {
    auto e = g.E[l.edge[v]];
    r.push_back(e.t);
    v = rev ? e.b : e.a;
  }
  if (!rev)
    reverse(r.begin(), r.end());
  return r;
}
static void directed(const ledger::Tape &g, const deque<Slot> &V, Linkage &D,
                     Linkage &B, int j, int goal = -1,
                     vector<int> bridge = {}) {
  vector<int> w = prefix(g, D, j, 0), t = prefix(g, B, goal < 0 ? j : goal, 1);
  cout << "route " << j << " " << w.size();

  int at = g.start;
  vector<int> path;
  auto follow = [&](int e) {
    path.push_back(at);
    int k = -1;
    for (int i : g.edges[0][at])
      if (g.E[i].t == e)
        k = g.E[i].b;
    assert(k >= 0);
    at = k;
    cout << " " << V[at].s.k << " " << e;
  };
  for (int e : w)
    follow(e);
  if (goal >= 0) {
    assert(at == j);
    State temp = V[j].s;
    for (int e : bridge) {
      bool ok = false;
      st::branches(temp, [&](int c) {
        if (c == e)
          ok = true;
      });
      assert(ok);
      st::act(temp, e);
      path.push_back(-1);
      cout << " " << temp.k << " " << e;
    }
    assert(Same()(temp, V[goal].s));
    at = goal;
  }
  for (int e : t)
    follow(e);
  assert(at == g.finish);
  cout << "\n";
  set<map<int, int>> seen;
  Linkage u(g.n);
  for (int i = 1; i < int(path.size()); i++) {
    int root = path[i];
    if (root < 0 || u.dist[root] >= 0)
      continue;
    int tag = i + 1;
    vector<int> q{root};
    u.dist[root] = 0;
    u.slot[root] = tag;
    for (int k = 0; k < int(q.size()); k++) {
      int x = q[k];
      for (int p : g.edges[0][x]) {
        auto e = g.E[p];
        int y = e.b;
        bool r = false;
        for (int t : g.edges[0][y])
          if (g.E[t].t == -e.t && g.E[t].b == x) {
            r = true;
            break;
          }
        if (!r)
          continue;
        if (u.dist[y] < 0) {
          u.dist[y] = u.dist[x] + 1;
          u.slot[y] = tag;
          u.edge[y] = p;
          q.push_back(y);
        } else if (u.dist[y] < u.dist[x] && g.E[u.edge[x]].a != y) {
          assert(u.slot[y] == tag);
          auto a = prefix(g, u, x, 0), b = prefix(g, u, y, 0);
          a.push_back(e.t);
          while (!b.empty()) {
            a.push_back(-b.back());
            b.pop_back();
          }
          map<int, int> v;
          for (int t : a) {
            auto &r = v[abs(t)];
            r += t > 0 ? 1 : -1;
            if (!r)
              v.erase(abs(t));
          }
          if (v.empty() || !seen.insert(v).second)
            continue;
          cout << "cycle " << j << " " << i;
          for (int t : a)
            cout << " " << t;
          cout << "\n";
        }
      }
    }
  }
}

static map<int, pair<int, vector<int>>> transit;
static void after_open(int id, int x, int y, int a, int b, int r,
                       const State &s, const Linkage &B,
                       const unordered_map<Slot, int, Signature, Equal> &ids) {
  // At least the original y remains unpaid. Permit old auxiliary actions
  // and at most one literal reversal of the first tagged loan.
  assert(r > OLD && types[r].u == x);
  deque<State> q{s};
  vector<pair<int, int>> prev{{-1, 0}};
  auto h = [&](int i) { return Hash()(q[i]); };
  auto e = [&](int i, int j) { return Same()(q[i], q[j]); };
  unordered_set<int, decltype(h), decltype(e)> reached(8, h, e);
  reached.insert(0);
  int found[2] = {}, finish[2] = {};
  auto path = [&](int j) {
    vector<int> p;
    for (; j; j = prev[j].first)
      p.push_back(prev[j].second);
    reverse(p.begin(), p.end());
    return p;
  };
  int open = 0;
  for (int j = 0; j < int(q.size()); j++) {
    assert(q[j].owes(y));
    if (q[j].k > s.k) {
      int flag = q[j].owes(x);
      found[flag]++;
      if (!q[j].blocked(a, y) && !q[j].blocked(b, y)) {
        finish[flag]++;
        State u = q[j];
        assert(u.has(y));
        u.close(y);
        u.act({1, y, a, b});
        u.step();
        auto z = ids.find({u, flag ? r : 0});
        int k = z == ids.end() ? -1 : z->second;
        if (k >= 0 && B.dist[k] >= 0 && !transit.count(id)) {
          int p = codes.at(key(a, b));
          auto v = path(j);
          v.insert(v.begin(), p);
          v.push_back(-p);
          transit[id] = {k, v};
        }
        cout << "pass " << id << " " << x << " " << y << " " << a << " " << b
             << " " << q[j].k << " " << u.k << " " << k << " "
             << (k >= 0 ? B.dist[k] : -2) << " " << flag;
        for (int e : path(j))
          cout << " " << e;
        cout << "\n";
      }
      continue;
    }
    open++;
    assert(open <= 30000);
    st::branches(q[j], [&](int k) {
      if (abs(k) > OLD && k != -r)
        return;
      State t = q[j];
      st::act(t, k);
      assert(t.owes(y));
      int j0 = q.size();
      q.push_back(t);
      if (reached.insert(j0).second)
        prev.push_back({j, k});
      else
        q.pop_back();
    });
  }
  cout << "after " << id << " " << x << " " << y << " " << a << " " << b << " "
       << q.size() << " " << open;
  for (int i : {0, 1})
    cout << " " << found[i] << " " << finish[i];
  cout << "\n";
}

static void survey(ledger::Tape &g, const deque<Slot> &V,
                   const unordered_map<Slot, int, Signature, Equal> &ids) {
  Linkage D(g.n), B(g.n), R(g.n), S(g.n);
  D.visit(g, 0, {g.start}, false);
  B.visit(g, 1, {g.finish}, false);
  for (Linkage *data : {&R, &S}) {
    int n;
    cin >> n;
    assert(n == (data == &R ? 130 : 412));
    vector<int> seeds;
    int v = 0;
    for (int j = 0; j < n; j++) {
      if (j)
        seeds.push_back(v);
      int q;
      cin >> q;
      int at = -1;
      for (int t : g.edges[0][v])
        if (g.E[t].t == q)
          at = g.E[t].b;
      v = at;
      assert(v >= 0);
    }
    assert(v == g.finish);
    data->visit(g, 0, seeds, true);
  }
  int active = 0, adv = 0, rev = 0;
  set<pair<int, int>> pairs, old, prior, term;
  set<int> extra;
  for (int j = 1; j < g.n; j++) {
    auto &s = V[j].s;
    int x = 0;
    for (int k = s.n; k < s.n + s.m; k++)
      if (!exterior::old[s.v[k]])
        x = s.v[k];
    if (!x)
      continue;
    s.branches(true, [&](State &v, Move z) {
      if (z.n != 2 || exterior::old[z.c])
        return;
      ++active;
      auto [a, b, y] = normalize(z);
      pair<int, int> point{x, y};
      pairs.insert(point);
      v.step();
      if (v.k != s.k)
        ++adv;
      else {
        after_open(j, x, y, a, b, int(V[j].mark) % 1024, v, B, ids);
        auto t = v;
        t.close(y);
        t.act({1, y, a, b});
        t.step();
        assert(Same()(s, t));
        ++rev;
        if (R.dist[j] >= 0)
          prior.insert(point);
        if (S.dist[j] >= 0)
          old.insert(point);
        if (B.dist[j] >= 0) {
          term.insert(point);
          if (R.dist[j] < 0 && S.dist[j] < 0)
            extra.insert(j);
        }
      }
      cout << "entry " << x << " " << y << " " << a << " " << b << " " << j
           << " " << s.k << " " << v.k << " " << D.dist[j] << " " << B.dist[j]
           << " " << R.dist[j] << " " << S.dist[j];
      auto &i = R.dist[j] >= 0 ? R : S;
      if (i.dist[j] >= 0) {
        cout << " " << i.slot[j];
        for (int r : prefix(g, i, j, 0))
          cout << " " << r;
      }
      cout << "\n";
    });
  }
  for (int j : extra)
    directed(g, V, D, B, j);
  for (const auto &[j, t] : transit) {
    assert(!extra.count(j));
    cout << "bridge " << j << " " << t.first;
    for (int e : t.second)
      cout << " " << e;
    cout << "\n";
    directed(g, V, D, B, j, t.first, t.second);
  }
  cout << "profiles " << active << " " << adv << " " << rev << " "
       << pairs.size() << " " << prior.size() << " " << old.size() << " "
       << term.size() << endl;
}
static void solve() {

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
      if (abs(i) > OLD && t.mark && abs(i) != abs(t.mark) % 1024)
        return;
      auto v = t;
      st::act(v.s, i);
      if (abs(i) > OLD) {
        int m = t.mark;
        if (!m)
          v.mark = i;
        else if ((m > 0) == (i > 0) || abs(m) >= 1024)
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
  survey(g, V, ids);
}
int main() {
  st::init();
  solve();
}
