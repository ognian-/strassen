// Two outstanding signed exterior labels on disjoint exterior terms.
#include "../fiftynine/_signed538.hpp"
#define main old_bank
#include "../fiftyseven/_bankcut.cpp"
#undef main
namespace lx {
using namespace st;
using namespace std;
struct Slot {
  State s;
  int p = 0, q = 0, linked = 0;
};
struct Signature {
  size_t operator()(const Slot &x) const {
    return Hash()(x.s) + x.linked * 91215873ULL + x.p * 16384139ULL +
           x.q * 0x9e3779b97f4a7c15ull;
  }
};
struct Equal {
  bool operator()(const Slot &a, const Slot &b) const {
    return a.linked == b.linked && a.p == b.p && a.q == b.q && Same()(a.s, b.s);
  }
};
int id(int i) { return abs(i) % 1024; }
int count(int i) { return (i < 0 ? -1 : 1) * (abs(i) / 1024 + 1); }
int add(int i, int e) {
  int c = count(i) + (e < 0 ? -1 : 1);
  return c ? (c < 0 ? -1 : 1) * (id(e) + 1024 * (abs(c) - 1)) : 0;
}
static void run(int limit, int trial, int mode) {
  st::init();
  const bool exact = mode == 1 || mode == 2, disjoint = mode == 0 || mode == 1;
  int n;
  cin >> n;
  std::vector<Tag> tags(OLD + 1);
  vector<int> block(OLD + 1);
  vector<vector<int>> denied(OLD + 1);
  for (int i = 1; i <= OLD; i++)
    tags[i] = types[i];
  std::map<int, std::vector<int>> joins, payments;
  for (int j = 0; j < n; j++) {
    int x, y, u, mask;
    cin >> x >> y >> u >> mask;
    block.push_back(mask);
    int size;
    cin >> size;
    denied.emplace_back(size);
    for (auto &t : denied.back())
      cin >> t;
    int i = tags.size();
    assert(i < 1024 && cin);
    tags.push_back({x, y, u});
    if (x >= 0 && y >= 0)
      joins[x].push_back(i);
    if (u >= 0 && (exact || old[u]))
      payments[u].push_back(i);
  }
  // The second obligation can share one hidden position with the first.
  // Position 1023 in q then refers to this special label. The parent cannot
  // be released until its child is settled. No hidden name survives release.
  struct Link {
    Tag child;
    int direction, single[2], stop[2];
    vector<int> columns[2];
  };
  vector<Link> links(1);
  vector<vector<int>> extensions(tags.size());
  int together[17] = {}, presence[2] = {}, linked_high = 0;
  constexpr int child = 1023;
  assert(tags.size() <= child);
  if (mode == 3) {
    int c;
    cin >> c;
    links.resize(c + 1);
    for (int i = 1; i <= c; i++) {
      auto &z = links[i];
      int parent;
      cin >> parent >> z.child.a >> z.child.b >> z.child.u >> z.direction >>
          z.single[0] >> z.single[1];
      assert(OLD < parent && parent < int(tags.size()));
      extensions[parent].push_back(i);
      for (int w = 0; w < 2; w++) {
        int n;
        cin >> z.stop[w] >> n;
        z.columns[w].resize(n);
        for (auto &k : z.columns[w])
          cin >> k;
      }
      assert(cin);
    }
  }
  auto common = [&](int i, int j) {
    if (!i || !j)
      return false;
    auto [x, y, z] = tags[id(i)];
    auto [a, b, c] = tags[id(j)];
    for (int u : {x, y, z})
      if (u >= 0 && !old[u] && (u == a || u == b || u == c))
        return true;
    return false;
  };
  auto hidden = [](Tag t) { return min({t.a, t.b, t.u}) < 0; };
  ledger::Tape g;
  g.start = 0;
  g.E = {{0, 1, codes.at(key(min(loan.a, loan.b), max(loan.a, loan.b)))}};
  deque<Slot> V{{}, {first, 0, 0}};
  vector<int> d{0, 1};
  auto h = [&](int i) { return Signature()(V[i]); };
  auto eq = [&](int i, int j) { return Equal()(V[i], V[j]); };
  unordered_set<int, decltype(h), decltype(eq)> ids(limit / 2, h, eq);
  ids.insert(1);
  int high = 0, total = 0, dated[17] = {};
  long long exposed[4] = {};
  set<pair<int, int>> pairs;
  for (int j = 1; j < int(V.size()); j++) {
    if (int(V.size()) > limit) {
      cout << "ceiling " << j << " " << V.size() << " " << g.E.size() << " "
           << d[j] << endl;
      return;
    }
    const auto &v = V[j];
    auto &s = v.s;
    if (v.q) {
      if (v.linked) {
        ++together[s.k];
        int a = count(v.p), b = count(v.q);
        ++presence[links[v.linked].direction * (a + b)];
        linked_high = max(linked_high, max(abs(a), abs(b)));
      }
      ++dated[s.k];
      ++total;
      ++exposed[2 * (v.p > 0) + (v.q > 0)];
      pairs.insert({v.p, v.q});
    }
    int l = d[j] + 1;
    if (l > 2 * trial || l - 1 + s.m > 2 * trial)
      continue;
    auto offer = [&](int i, int use, int link = 0) {
      int a = abs(i);
      if (!use && a > OLD &&
          (v.q || (exact && id(v.p) == a) || (disjoint && common(i, v.p))))
        return;
      auto [x, y, u] = a == child ? links[link].child : tags[a];
      if (i > 0) {
        if (!use && (x < 0 || y < 0))
          return;
        if (s.k == 16 || !s.missing(seq[s.k]))
          return;
        Move next = seq[s.k];
        auto good = [&](int t) {
          return t < 0 || (t != next.a && (next.n == 1 || t != next.b) &&
                           s.has(t) && !s.owes(t));
        };
        if (!good(x) || !good(y) || (u >= 0 && s.blocked(u, x, y)))
          return;
      } else {
        if (u < 0 && !use)
          return;
        if ((u >= 0 && (!s.has(u) || !s.owes(u))) ||
            (x >= 0 && s.blocked(x, u)) || (y >= 0 && s.blocked(y, u)))
          return;
      }
      Slot w = v;
      int occupied =
          v.linked ? links[v.linked].direction * (count(v.p) + count(v.q)) : 0;
      if (link) {
        const auto &l = links[link];
        w.linked = link;
        if (use == 3)
          w.q = i;
        else if (use == 2)
          w.q = add(v.q, i);
        else
          w.p = add(v.p, i);
        if (!w.p)
          return;
        int p = count(w.p) * l.direction,
            q = w.q ? -count(w.q) * l.direction : 0;
        occupied = p - q;
        if (p < 1 || q < 0 || occupied < 0 || occupied > 1 ||
            (l.single[0] && p > 1) || (l.single[1] && q > 1))
          return;
        if (!w.q)
          w.linked = 0;
      } else if (a > OLD) {
        if (use == 1)
          w.p = add(v.p, i);
        else if (use == 2)
          w.q = add(v.q, i);
        else if (!v.p)
          w.p = i;
        else
          w.q = i;
        if (!w.p || (w.q && id(w.q) < id(w.p)))
          swap(w.p, w.q);
        high = max({high, abs(count(w.p)), abs(count(w.q))});
      }
      if (i > 0) {
        if (x >= 0)
          w.s.erase(x);
        if (y >= 0)
          w.s.erase(y);
        if (u >= 0) {
          w.s.insert(u);
          w.s.open(u);
        }
      } else {
        if (u >= 0) {
          w.s.close(u);
          w.s.erase(u);
        }
        if (x >= 0)
          w.s.insert(x);
        if (y >= 0)
          w.s.insert(y);
      }
      auto clash = [&](int i) {
        for (int x : denied[id(i)])
          if (w.s.has(x))
            return true;
        return false;
      };
      int mask;
      if (w.linked) {
        const auto &l = links[w.linked];
        for (int x : l.columns[occupied])
          if (w.s.has(x))
            return;
        mask = l.stop[occupied];
      } else {
        if (clash(w.p) || clash(w.q))
          return;
        mask = block[id(w.p)] | block[id(w.q)];
      }
      while (w.s.k < 16 && !(mask >> w.s.k & 1)) {
        auto z = seq[w.s.k];
        if (w.s.missing(z) || w.s.blocked(z.c, z.a, z.n == 2 ? z.b : -1) ||
            (z.n == 1 && w.s.blocked(z.b, z.a)))
          break;
        w.s.act(z);
        ++w.s.k;
      }
      if (l + w.s.m > 2 * trial)
        return;
      V.push_back(w);
      auto [it, ok] = ids.insert(V.size() - 1);
      if (ok)
        d.push_back(l);
      else
        V.pop_back();
      g.E.push_back({j, *it, (exact || a <= OLD) ? i : (i > 0 ? 311 : -311)});
    };
    branches(s, [&](int i) {
      if (abs(i) <= OLD)
        offer(i, 0);
    });
    if (v.linked) {
      for (int sign : {1, -1}) {
        offer(sign * id(v.p), 1, v.linked);
        offer(sign * child, 2, v.linked);
      }
      continue;
    }
    if (mode == 3 && v.p && !v.q)
      for (int child_link : extensions[id(v.p)])
        if (count(v.p) == links[child_link].direction)
          offer(-child * links[child_link].direction, 3, child_link);
    for (int k = 1; k <= 2; k++) {
      int j = k == 1 ? v.p : v.q;
      if (!j || (k == 2 && j == v.p))
        continue;
      int i = id(j);
      if (j < 0 || !hidden(tags[i]))
        offer(i, k);
      if (j > 0 || !hidden(tags[i]))
        offer(-i, k);
    }
    if (!v.q) {
      if (s.k < 16 && s.missing(seq[s.k]))
        for (int k = 0; k < s.n; k++)
          for (int i : joins[s.v[k]])
            offer(i, 0);
      for (int k = s.n; k < s.n + s.m; k++)
        if (k == s.n || s.v[k - 1] != s.v[k])
          for (int i : payments[s.v[k]])
            offer(-i, 0);
    }
  }
  g.n = int(V.size());
  V.push_back({goal, 0, 0});
  assert(ids.count(V.size() - 1));
  g.finish = *ids.find(V.size() - 1);
  V.pop_back();
  cout << "graph " << g.n << " " << g.E.size() << " " << total << " "
       << pairs.size() << " " << high << " " << d[g.finish] << endl;
  cout << "dates";
  for (auto x : dated)
    cout << " " << x;
  cout << endl;
  cout << "signs";
  for (auto x : exposed)
    cout << " " << x;
  cout << endl;
  if (mode == 3) {
    cout << "linked " << linked_high << " " << presence[0] << " "
         << presence[1];
    for (int x : together)
      cout << " " << x;
    cout << endl;
  }
  ids.clear();
  V.clear();
  g.build();
  unit = 1;
  depth = trial;
  if (!g.cut(2 * depth, 2 * depth, false))
    return;
  unit = 2;
  for (int i = 1; i <= 630; i++) {
    int t = exterior::tariff[i];
    if (i == 142)
      t = -5;
    if (i == 259)
      t = -8;
    ledger::z[630 + i] = t;
    ledger::z[630 - i] = -t;
    R x = i * R(0x9e3779b97f4a7c15ull);
    for (int k = 0; k < 4; k++)
      x = (x ^ (x >> 31)) * R(0xbf58476d1ce4e5b9ull);
    residue[i] = x;
  }
  budget = unit * 2 * depth;
  if (!g.cut(budget, 2 * depth, false))
    return;
  if (g.n >= 30000) {
    cout << "interior-ceiling " << g.n << endl;
    return;
  }
  g.distances[1] = g.walk(true, 4096);
  stop = 4000000;
  test(g, 70);
}
} // namespace lx
int main(int argc, char **argv) {
  assert(argc == 4);
  lx::run(atoi(argv[1]), atoi(argv[2]), atoi(argv[3]));
}
