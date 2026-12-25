// Forward reachability for physical schedules, plus separately charged
// depth-first decisions. The policy never reads distances or heights.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <tuple>
#include <unordered_map>
#include <vector>
using namespace std;
using mask = uint64_t;
constexpr mask terminal = mask(1) << 48;
mask bit(int j) { return mask(1) << (j - 19); }
struct Node;
struct Edge {
  int i;
  Node *y;
};
struct Node {
  int load = 0, ones = 0, cost = 999, height = 0, epoch = -1;
  mask tried = 0, yes = 0;
  bool done = false;
  vector<Edge> edges;
};
bool before(const Edge &a, const Edge &b) {
  return tuple(a.y->load, -a.y->ones, a.i) < tuple(b.y->load, -b.y->ones, b.i);
}
struct Graph {
  unordered_map<mask, Node> nodes;
  mask uses[67]{}, args[67]{};
  int a[67]{}, b[67]{}, nedges = 0;
  Node *build(mask m, int load, int ones) {
    auto [at, ok] = nodes.try_emplace(m);
    auto &u = at->second;
    if (!ok) {
      assert(u.load == load && u.ones == ones);
      return &u;
    }
    u.load = load;
    u.ones = ones;
    if (!m) {
      u.done = true;
      assert(load <= 14);
      u.cost = 0;
      return &u;
    }
    for (mask w = m; w; w &= w - 1) {
      int i = 19 + countr_zero(w);
      if (args[i] & m)
        continue;
      int h = load + 1, t = ones + (popcount(uses[i]) == 1);
      mask next = m ^ bit(i);
      for (int j : {a[i], b[i]}) {
        int count = popcount(uses[j] & (next | terminal));
        h -= count == 0;
        t += (count == 1) - (count == 0);
      }
      if (h > 17)
        continue;
      Node *y = build(next, h, t);
      ++nedges;
      u.edges.push_back(Edge{i, y});
      u.height = max(u.height, y->height + 1);
      u.cost = min(u.cost, y->cost + max(load - 14, 0) + max(load - 15, 0));
    }
    return &u;
  }
  Node *read(int out) {
    for (int i = 19; i <= 66; i++) {
      cin >> a[i] >> b[i];
      assert(a[i] != b[i]);
      for (int j : {a[i], b[i]}) {
        if (j >= 19)
          args[i] |= bit(j);
        uses[j] |= bit(i);
      }
    }
    for (int i = 0, x; i < out; i++) {
      cin >> x;
      uses[x] |= terminal;
    }
    int l = 0, q = 0;
    for (int j = 1; j <= 66; j++) {
      int k = popcount(uses[j]);
      if (j >= 19)
        assert(k);
      else {
        l += k != 0;
        q += k == 1;
      }
    }
    assert(l == 15);
    auto *r = build(terminal - 1, l, q);
    assert((r->height == 48) == (r->cost < 999));
    return r;
  }
};
struct Choice {
  int tag, work = 0, states = 0, depths = 0;
  mask reads = 0, ok = 0;
  bool opening = true;
  bool probe(Node *u, int d) {
    if (u->epoch != tag) {
      u->tried = u->yes = 0;
      u->epoch = tag;
    }
    mask key = mask(1) << d;
    if (u->tried & key)
      return u->yes & key;
    u->tried |= key;
    ++states;
    if (!d || u->done) {
      u->yes |= key;
      return true;
    }
    for (auto [i, v] : u->edges) {
      ++work;
      if (opening)
        reads |= bit(i);
      if (probe(v, d - 1)) {
        u->yes |= key;
        return true;
      }
    }
    return false;
  }
  void run(Node *r) {
    // 0 six, 1 eleven, 2 all opening, 3 lazy opening,
    // 4 passive bit, 5 paid bit, 6 eleven on all ties.
    Node *u = r;
    vector<int> path;
    int loss = -1, cost = 0;
    while (!u->done) {
      cost += max(0, u->load - 14) + max(0, u->load - 15);
      work += int(u->edges.size());
      vector<Edge> candidates = u->edges;
      bool lazy = tag == 3;
      if (lazy)
        sort(candidates.begin(), candidates.end(), before);
      vector<Edge> H;
      int light = 99;
      for (auto e : candidates) {
        if (lazy && e.y->load > light)
          break;
        if (!probe(e.y, tag == 1 ? 11 : 6))
          continue;
        if (opening)
          ok |= bit(e.i);
        if (e.y->load < light) {
          light = e.y->load;
          H.clear();
        }
        if (e.y->load == light)
          H.push_back(e);
        if (lazy && (!opening || H.size() == 2))
          break;
      }
      if (H.empty())
        break;
      Edge choice = *min_element(H.begin(), H.end(), before);
      mask snapshot = reads;
      bool sensor = reads & bit(62);
      if (opening && tag == 4 && sensor && H.size() > 1) {
        for (auto e : H)
          if (e.i == 23)
            choice = e;
      }
      if (H.size() > 1 && (tag == 6 || (opening && (tag == 2 || tag == 3 ||
                                                    (tag == 5 && sensor))))) {
        ++depths;
        if (lazy) {
          bool found = false;
          for (auto e : candidates)
            if (e.y->load == light && probe(e.y, 11)) {
              choice = e;
              found = true;
              break;
            }
          if (!found)
            break;
        } else {
          bool found = false;
          for (auto e : H)
            if (probe(e.y, 11)) {
              if (!found || before(e, choice))
                choice = e;
              found = true;
            }
        }
      }
      reads = snapshot;
      // Only after choosing the edge, audit where feasibility was lost.
      if (u->cost < 999 && choice.y->cost >= 999) {
        assert(loss == -1);
        loss = int(path.size());
      }
      opening = false;
      path.push_back(choice.i);
      u = choice.y;
    }
    if (u->done)
      assert(cost >= r->cost && loss < 0 && path.size() == 48);
    else if (r->cost < 999)
      assert(loss >= 0);
    cout << ' ' << work << ' ' << states << ' ' << depths << ' ' << reads << ' '
         << ok << ' ' << loss << ' ' << (u->done ? cost : -1) << ' '
         << path.size();
    for (auto x : path)
      cout << ' ' << x;
  }
};

// Costs of computing these oracle statistics are outside online use.
bool completes(Node *u, int d, int kind) {
  bool start = true;
  while (!u->done) {
    vector<Edge> H;
    int light = 99;
    for (auto e : u->edges) {
      if (e.y->cost == 999 && e.y->height < (kind == 0 ? d : 6))
        continue;
      if (e.y->load < light) {
        light = e.y->load;
        H.clear();
      }
      if (e.y->load == light)
        H.push_back(e);
    }
    assert(!H.empty());
    Edge choice = *min_element(H.begin(), H.end(), before);
    if (H.size() > 1 && (kind == 1 || (kind == 2 && start))) {
      bool found = false;
      for (auto e : H)
        if (e.y->cost < 999 || e.y->height >= d) {
          if (!found || before(e, choice))
            choice = e;
          found = true;
        }
    }
    if (choice.y->cost == 999)
      return false;
    u = choice.y;
    start = false;
  }
  return true;
}
#ifndef ACTIVE_TIE
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int j, out;
  while (cin >> j >> out) {
    Graph g;
    auto *r = g.read(out);
    mask viable = 0;
    for (auto [i, u] : r->edges)
      if (u->cost < 999)
        viable |= bit(i);
    cout << j << ' ' << g.nodes.size() << ' ' << g.nedges << ' ' << r->height
         << ' ' << r->cost << ' ' << viable;
    for (int kind = 0; kind < 3; kind++) {
      mask a = 0;
      if (r->cost < 999)
        for (int d = kind ? 6 : 0; d <= 47; d++)
          if (completes(r, d, kind))
            a |= mask(1) << d;
      cout << ' ' << a;
    }
    for (int k = 0; k < 7; k++) {
      Choice strategy{k};
      strategy.run(r);
    }
    cout << '\n';
  }
}

#endif
