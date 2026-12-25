#define ACTIVE_TIE
#include "horizon.cpp"

// Run the same depth-limited viability computation with one reordering.
// At the four targeted cuts charge the whole row before choosing a branch.
struct Rule : Choice {
  bool seen = false, paired = false;
  int paid = 0;
  bool directed(Node *u, int stage) {
    int d = 7 - stage;
    mask key = mask(1) << d;
    assert(u->epoch != tag);
    u->tried = key;
    u->yes = 0;
    u->epoch = tag;
    ++states;
    auto E = u->edges;
    paid += int(E.size());
    work += int(E.size());
    if (stage == 4) {
      seen = true;
      for (auto e : E)
        if (e.i >= 50)
          paired = true;
    } else {
      int gate = stage == 1 ? 31 : stage == 2 ? 37 : 41;
      auto pos =
          find_if(E.begin(), E.end(), [&](Edge e) { return e.i == gate; });
      assert(pos != E.end());
      rotate(E.begin(), pos, pos + 1);
    }
    bool first = true;
    for (auto e : E) {
      bool value =
          (stage < 4 && first) ? directed(e.y, stage + 1) : probe(e.y, d - 1);
      if (value) {
        u->yes = key;
        return true;
      }
      first = false;
    }
    return false;
  }
  void walk(Node *r, int depth, bool lazy, bool active) {
    Node *u = r;
    vector<int> path;
    int loss = -1, cost = 0;
    while (!u->done) {
      cost += max(0, u->load - 14) + max(0, u->load - 15);
      work += int(u->edges.size());
      vector<Edge> H = u->edges;
      sort(H.begin(), H.end(), before);
      Edge choice{-1, nullptr};
      if (opening && active) {
        auto a = find_if(H.begin(), H.end(), [](Edge e) { return e.i == 24; });
        assert(a != H.end());
        directed(a->y, 1);
        assert(seen);
        for (auto e : H)
          if (!lazy || e.i == (paired ? 19 : 39)) {
            if (probe(e.y, 6) && e.i == (paired ? 19 : 39))
              choice = e;
          }
      } else {
        for (auto e : H)
          if (probe(e.y, depth)) {
            if (choice.i < 0)
              choice = e;
            if (lazy)
              break;
          }
      }
      if (choice.i < 0)
        break;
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
    if (active)
      assert(loss != 0);
    cout << ' ' << work << ' ' << states << ' ' << paid << ' ' << paired << ' '
         << loss << ' ' << (u->done ? cost : -1) << ' ' << path.size();
    for (auto x : path)
      cout << ' ' << x;
  }
};
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int j, out;
  while (cin >> j >> out) {
    Graph g;
    auto *r = g.read(out);
    cout << j;
    for (int k = 0; k < 15; k++) {
      Rule strategy{};
      strategy.tag = k;
      strategy.walk(r, k ? 6 + (k - 1) % 7 : 6, k != 0, k < 8);
    }
    cout << '\n';
  }
}
